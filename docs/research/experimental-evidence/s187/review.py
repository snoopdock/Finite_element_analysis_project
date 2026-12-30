"""Reconcile observer archives against independent R1, R5, M3 identities."""
from pathlib import Path
import collections
import copy
import hashlib
import json
import sys
import zipfile
import xml.etree.ElementTree as ET


def require(value, reason):
    if not value:
        raise ValueError(reason)


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,allow_nan=False).encode()).hexdigest()


def same(a,b):
    return digest(a)==digest(b)


def reconcile(root, archive, out):
    def ledger(step):
        return json.loads(next((root/'docs/audit-engine').glob('AE-46-S1.'+step+'-*.json')).read_bytes())
    catalog=ledger('85')['catalog']
    selected={k:v for k,v in catalog['audit'].items() if v[1]=='composite'}
    r1=ledger('75')['cases']
    r5=ledger('80')
    require(len(selected)==336 and len(catalog['audit'])==1125,'cohort')
    expected_commit=Path(__file__).with_name('candidate.txt').read_text().strip()
    require(hashlib.sha256(Path(__file__).with_name('observe.py').read_bytes()).hexdigest()==ledger('87')['observer_sha256'],'observer')
    with zipfile.ZipFile(archive) as z:
        require(len(set(z.namelist()))==len(z.namelist()) and z.testzip() is None,'unreadable archive')
        runs={mode:json.loads(z.read(mode+'.json'),parse_constant=lambda value: {'nonfinite_float':value}) for mode in ('e46','e54','current','inner')}
        environment=hashlib.sha256(z.read('dependencies.txt')).hexdigest()
    for mode,run in runs.items():
        historical=mode in r5['replays']
        pin=r5['replays'][mode]['receipt'] if historical else dict(commit=expected_commit,tree='4a29109c227bbb7d47971fba24dfab357166fbbf')
        require(run['mode']==mode and all(run[k]==pin[k] for k in ('commit','tree')),'source')
        ids={k for k in selected if not historical or r5['cases'][k][2]==mode}
        require(set(run['rows'])==ids,'identity drift')
        for k,r in run['rows'].items():
            require(r['outcomes']['setup']==r['outcomes']['teardown']=='passed','environment')
            require(r['outcomes']['call'] in ('passed','failed'),'incomplete')
            path=k.split('::')[0]
            if historical or mode=='current':
                require(run['sources'][path]['blob']==catalog['files'][path],'entry blob')
            if historical:
                require(r['outcomes']['call']=='passed' and r['receipts'] and r['events'],'historical replay')
    rows={}
    original=archive.with_name('original.zip')
    require(hashlib.sha256(original.read_bytes()).hexdigest()==ledger('75')['archives']['18079226932'],'JUnit provenance')
    with zipfile.ZipFile(original) as z:
        origin=json.loads(z.read('batch_report.json'))
        junit={}
        for case in ET.fromstring(z.read('results.xml')).iter('testcase'):
            path=case.get('file')
            name=path+'::'+case.get('name')
            if name in selected:
                require(name not in junit and origin['selected_blob_sha1'][path]==catalog['files'][path],'JUnit identity')
                failure=case.find('failure')
                require(failure is not None and selected[name][0] in failure.text,'original stop')
                junit[name]=dict(error=failure.get('message').splitlines()[0],failure_sha256=hashlib.sha256(failure.text.encode()).hexdigest())
        require(set(junit)==set(selected),'missing JUnit')
    for k in sorted(selected):
        mode=r5['cases'][k][2]
        old,now,probe=[runs[m]['rows'][k] for m in (mode,'current','inner')]
        require(r1[k][1]==selected[k][0]==r5['cases'][k][0],'stop')
        entry=k.split('::')[0]
        def counts(r):
            return dict(collections.Counter(e[2] for e in r['events']))
        key=old['params']['label']
        architecture=old['params'].get('architecture')
        require(k.endswith('['+key+('-'+architecture if architecture else '')+']'),'parameter substitution')
        rows[k]=dict(original=r1[k][:2],historical=mode,procedure=old['params']['procedure'],
            fixture_match=same(old['params'],now['params']) and same(now['params'],probe['params']),
            current=now['outcomes']['call'],inner='unavailable' if probe.get('missing') else probe['outcomes']['call'],
            observations=[counts(r) for r in (old,now,probe)],trace_digests=[digest(r) for r in (old,now,probe)],
            disposition='INSUFFICIENT_EVIDENCE')
    for mode in ('residual','alias','exact','fault'):
        with zipfile.ZipFile(archive.with_name(mode+'.zip')) as z:
            require(hashlib.sha256(z.read('dependencies.txt')).hexdigest()==environment,'dependencies')
            runs[mode]=json.loads(z.read(mode+'.json'),parse_constant=lambda v: {'nonfinite_float':v})
            require(all(runs[mode][f]==runs['current'][f] for f in ('commit','tree')),'supplement source')
    residual=runs['residual']['rows']
    require(set(residual)=={k for k,r in rows.items() if r['inner']!='passed'} and len(residual)==95,'followup coverage')
    failed={k for k,r in residual.items() if r['outcomes']['call']=='failed'}
    require(len(failed)==2 and set(runs['alias']['rows'])=={'networkx','scipy'},'alias scope')
    for k,row in rows.items():
        m=row['historical']
        old=runs[m]['rows'][k]
        route='residual' if k in residual else 'inner'
        test=runs[route]['rows'][k]
        require(row['fixture_match'] and same(old['params'],test['params']),'fixture')
        require(row['current']=='failed','unexpected current pass')
        require(runs['current']['rows'][k]['failure'].startswith('E   '+junit[k]['error']),'different failure signature')
        row.update(junit=junit[k],entry_blob=catalog['files'][k.split('::')[0]])
        row.update(artifact=r1[k][-1],fixture_sha=digest(old['params']),route=route)
        if route=='residual':
            row['trace_digests'].append(digest(test))
            row['observations'].append(counts(test))
            row['residual']=test['outcomes']['call']
        h=old['receipts'][0][1]
        h=h.get('production_receipt',h.get('observations',h))
        label=old['params']['label']
        row['boundary']=r5['cases'][k][1]
        if k in failed:
            backend=label.removeprefix('alias_')
            require(label=='alias_'+backend and backend in runs['alias']['rows'],'wrong alias')
            actual=runs['alias']['rows'][backend]
            alias_check(actual,h)
            row.update(route='alias/'+backend,comparison='receiver-specific occurrences',match=True)
            row['trace_digests'].append(digest(actual))
            continue
        require(not test.get('missing') and set(test['outcomes'].values())=={'passed'},'missing witness')
        helper_files={e[0] for e in test['events'] if e[2]=='pass' and e[0]!=k.split('::')[0]}
        def sequence(mode):
            return [[p,runs[mode]['sources'][p]['blob'],line] for p,line,kind,*_ in runs[mode]['rows'][k]['events']
                    if kind=='pass' and p in helper_files]
        a,b=sequence(m),sequence(route)
        row['helper_sites']=[len(a),len(b),bool(a) and a==b]
        current=test['receipts']
        v=current[0][1] if current else {}
        if h.get('receipts'):
            row.update(comparison='nested receipts',match=same(h['receipts'],current))
            if not row['match']:
                def differences(a,b,path=''):
                    if same(a,b):
                        return []
                    if type(a)==type(b)==dict and a.keys()==b.keys():
                        return [x for i in a for x in differences(a[i],b[i],path+'/'+str(i))]
                    if type(a)==type(b)==list and len(a)==len(b):
                        return [x for i in range(len(a)) for x in differences(a[i],b[i],path+'/'+str(i))]
                    return [path]
                row['difference_paths']=differences(h['receipts'],current)
                require(len(row['difference_paths'])==1 and row['difference_paths'][0].endswith('/source'),'unexpected fault difference')
                follow=runs['fault']['rows'][k]
                require(same(follow['params'],old['params']) and follow['outcomes']==old['outcomes'],'fault followup')
                row['trace_digests'].append(digest(follow))
                row['observations'].append(counts(follow))
                row['route']='fault'
                def locate(receipts):
                    entry=receipts[0][1]
                    point=entry.get('original_state') or entry['reached'][0]
                    return point.get('state',point)['source']
                source=locate(follow['receipts'])
                expected='audit_engine/semantic_audit/graph/analysis/traversal.py' if 'p8_final' in k else 'graph_engine/algorithms/bounded_traversal.py'
                require(source.endswith('/measured/'+expected),'fault source')
                require(differences(h['receipts'],follow['receipts'])==row['difference_paths'],'fault witness drift')
                row.update(historical_frame=locate(h['receipts']),production_frame=source)
        elif label.startswith('container_'):
            row.update(comparison='legacy rows and absent tokens',match=same([h['rows'],[None]*len(h['rows'])],v))
        elif label.startswith(('cap_','override_')) or label=='adjacency_append':
            target=['list',[['list',h['effects']],['list',[['tuple',t] for t in h['tokens']]],None,h['stop']]]
            row.update(comparison='effects tokens error stop',match=same(target,v))
        elif 'checked' in h and 'summary' in v:
            row.update(comparison='summary and delta',match=same([h['checked'],h['delta']],[v['summary'],v['delta']]))
        elif label.startswith('mutation_'):
            fields=['case','reached','restored_equal','actual_events','A','B']
            row['fields']={f:same(h[f],v[f]) for f in fields}
            row.update(comparison='mutation',match=all(row['fields'].values()))
        elif label.startswith(('replay_','admission_fault_')):
            exact=runs['exact']['rows'][label]
            row['trace_digests'].append(digest(exact))
            row['route']='exact/'+label
            n=int(label.startswith('replay_'))
            require(same([exact['states'],len(exact['drives'])],[n,n]),'entry counts')
            row.update(comparison='original query or admission and drive count',match=all(same(h[f],t) for f,t in exact['payload'].items()))
        elif label in ('alias_reference','alias_reference_owned','legacy_plain','trusted_alias'):
            tokens=h.get('effect_tokens',h.get('tokens'))
            row.update(comparison='pending tokens and examined',match=same([[t[0] for t in tokens],len(tokens)],[v['tokens'],v['examined']]))
        elif label=='alias_swap':
            row.update(comparison='swap and discriminator',match=same([h['public_result_equal'],h['explicit_B_C'],[[t[0],t[2]] for t in h['actual_effect_tokens']]], [v['public_equal'],v['position_discriminator'],v['negative']]))
        elif label=='forced_fallback':
            row.update(comparison='fallback order and examined',match=same([h['tokens'],h['examined']],v))
        elif label.startswith('igraph_'):
            p=h['receipt']
            if 'adapter_batches' in v:
                row.update(comparison='igraph receipt',match=same(p,v))
            else:
                row.update(comparison='igraph batches and events',match=same([p['adapter_batches'],p['candidate_effect_events']],[v['adapter_deliveries'],v['actual_events']]))
        elif label.startswith('native_legacy_'):
            row.update(comparison='untagged tokens and delta',match=same([h['tokens'],h['delta']],[v['tokens'],v['delta']]))
        elif label.startswith('untagged_'):
            row.update(comparison='untagged effects',match=same(h['effects'],v['effects']))
        elif label in ('association_storage','sort_fault','sort_visibility','trusted_bypass','trusted_growth'):
            row.update(comparison='builder properties',match=all(same(v[f],t) for f,t in h.items()))
        elif label in ('legacy_alias_reverse','exact_list'):
            row.update(comparison='legacy length and helper completion',match=h['equal'] is True and same(v,[2 if label=='legacy_alias_reverse' else 1]))
        else:
            row.update(comparison='unpaired',match=None)
    controls=challenge(runs)
    result=dict(original_commit=origin['source_commit'],original_tree=origin['source_tree'],candidate=expected_commit,environment=environment,controls=controls,rows=rows)
    if out:
        out.write_text(json.dumps(result,sort_keys=True,indent=1)+'\n')
    print(collections.Counter((r['comparison'],r['match']) for r in rows.values()))
    print('helper order matches',sum(r.get('helper_sites',[False])[-1] for r in rows.values()),controls)
    return rows


def alias_check(actual,h):
    require(actual['distinct'] and actual['equal'] and actual['restored'] and
            same([actual['examined'],actual['evidence']],[2,1]),'alias output')
    require(same(actual['global_tokens'],[0,1,0,1]) and same([d['native'] for d in actual['drives']],[True,False]),'receiver')
    require(same(actual['delta'],dict(native_adjacency_lookups=2,native_edge_occurrences_read=2,
        parity_failures=0,parity_verified_queries=1,queries_attempted=1,queries_failed=0,queries_succeeded=1)),'parity')
    for d in actual['drives']:
        candidates=[[e[1],[p[0] for p in e[2]]] for e in d['events'] if e[0]=='candidates']
        effects=[e[1] for e in d['events'] if e[0]=='effect']
        require(same(d['tokens'],[0,1]) and same(effects,d['tokens']) and
                same(candidates,h['candidate_tokens']) and same(effects,[e[0] for e in h['effect_tokens']]),'occurrence')


def challenge(runs):
    # Corrupt copies only. Bind to the archived full ID and ordered helper observations.
    def find(mode,suffix):
        key,=[k for k in runs[mode]['rows'] if k.endswith('['+suffix+']')]
        return key
    key=find('e46','legacy_pickle-B')
    path=key.split('::')[0]
    other=find('e46','legacy_pickle-E')
    def fingerprint(k):
        r=runs['inner']['rows'][k]
        return dict(identity=k,fixture=digest(r['params']),blob=runs['current']['sources'][path]['blob'],
                    helpers=[e[:3] for e in r['events'] if e[2]=='pass' and e[0]!=path],
                    wrapper=runs['current']['rows'][k]['outcomes']['call'])
    base=fingerprint(key)
    old=runs['e46']['rows'][key]
    base.update(fixture=digest(old['params']),blob=runs['e46']['sources'][path]['blob'],
                helpers=[e[:3] for e in old['events'] if e[2]=='pass' and e[0]!=path],wrapper='failed')
    require(base['helpers'] and fingerprint(other)['helpers']==base['helpers'] and base['wrapper']=='failed','control setup')
    controls=[]
    def reject(name,fn,*args):
        try:
            fn(*args)
        except ValueError as exc:
            require(str(exc)==name,'unrelated rejection')
            controls.append(name)
        else:
            raise ValueError('accepted '+name)
    def validate(r):
        for f in base:
            require(same(base[f],r[f]),f)
    validate(fingerprint(key))
    for f,value in dict(identity=other,fixture=fingerprint(other)['fixture'],blob='0'*40,
                        helpers=base['helpers'][:-1],wrapper='passed').items():
        reject(f,validate,dict(base,**{f:value}))
    h=runs['e54']['rows'][find('e54','alias_networkx')]['receipts'][0][1]['production_receipt']
    for tokens in ([1,0],[False,1]):
        changed=copy.deepcopy(runs['alias']['rows']['networkx'])
        changed['drives'][0]['tokens']=tokens
        reject('occurrence',alias_check,changed,h)
    return controls[:-2]+['swapped occurrences','bool token']


if __name__=='__main__':
    reconcile(*map(Path,sys.argv[1:]))
