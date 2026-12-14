"""Review the original failed run, and test C01 on explicitly synthetic ledgers."""
import collections, copy, json, zipfile, argparse
from pathlib import Path
import verify_g024c as v
from g024d_expansion_audit import verify_expansions

parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('archive',type=Path);parser.add_argument('output',type=Path);args=parser.parse_args();archive=args.archive
v.need(v.sha(archive.read_bytes())=='dff4310ba2c1e11171c8848ef932fea2b5af39250eaba1d145c30ff87826f6b2','archive pin')

def path(out,start,goal):
    pred={start:None};q=[start]
    for s in q:
        if s==goal:
            p=[]
            while pred[s] is not None:
                e=pred[s];p.append(e);s=e[0]
            return p[::-1]
        for e in out[s]:
            if e[1] not in pred:pred[e[1]]=e;q.append(e[1])
    return None

def lasso(edges,root,acc):
    out=collections.defaultdict(list)
    for e in sorted(edges):out[e[0]].append(e)
    for a in sorted(acc):
        p=path(out,root,a)
        if p is None:continue
        for e in out[a]:
            back=path(out,e[1],a)
            if back is not None:return p,[e]+back
    return None

review=[];fixtures={}
with zipfile.ZipFile(archive) as z:
    v.need(z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==16,'CRC/unique inventory')
    v.need(z.read('grammar-before.json')==z.read('grammar-after.json'),'grammar unchanged')
    for i in range(1,7):
        raw=z.read(f'ltl-{i}.log');r=v.records(raw);proj,start,S,A,L,adj,roles=v.validate_graph(r,True)
        v.need(roles=={'BINARY':806,'FLAG':358} and r['COMPLETE']==[['LIVE_GTS']],'live')
        B={a:b=='true' for a,b in r['B']};autom={e:(a,b) for e,a,b,_ in r['A']};guards={(s,e):t=='true' for s,e,t in r['G']};lit=collections.defaultdict(list)
        for e,a,n in r['L']:lit[e].append((a,n=='true'))
        v.need(len(guards)==240*len(autom)==len(r['G']),'guard coverage')
        for (s,e),t in guards.items():v.need(t==all((proj[s] in L[a])!=n for a,n in lit[e]),'guard truth')
        P={i:(s,b) for i,s,b,*_ in r['P']};root,bstart,n,m,opened,steps,hasnext,interrupted,done,rs=r['PRODUCT'][0];done=done=='true';steps=int(steps);v.need(interrupted=='false','interruption')
        model=[(a,b,rule) for a,b,rule,prop,role,label in r['T'] if role=='BINARY'];by={s for s,_,_ in model};model.extend((s,s,'@completion') for s in proj if s not in by)
        out=collections.defaultdict(list);loc=collections.defaultdict(list)
        for a,b,rule in model:out[a].append((b,rule))
        for e,(a,b) in autom.items():loc[a].append((e,b))
        q=[(start,bstart)];reach=set(q);exp=collections.Counter()
        for s,b in q:
            for e,b2 in loc[b]:
                if guards[s,e]:
                    for t,rule in out[s]:
                        dst=(t,b2);exp[((s,b),dst,rule)]+=1
                        if dst not in reach:reach.add(dst);q.append(dst)
        act=collections.Counter((P[a],P[b],rule) for a,b,rule in r['X']);v.need(set(act)<=set(exp) and set(P.values())<=reach,'support subset')
        w=lasso(act,P[root],{p for p in P.values() if B[p[1]]});full=lasso(exp,(start,bstart),{p for p in reach if B[p[1]]})
        v.need(bool(w)==bool(full)==done,'acceptance');v.need(done==(i in (2,3,6)),'expected verdict')
        if not done:v.need(set(act)==set(exp) and set(P.values())==reach and int(opened)==0 and hasnext=='false','positive support closure')
        witness=None
        if w:
            def convert(e):return [v.key(proj[e[0][0]]),v.key(proj[e[1][0]]),e[2],e[0][1],e[1][1]]
            prefix,cycle=map(lambda a:list(map(convert,a)),w);trace=[x[0] for x in prefix+cycle];h=lambda s:s.startswith('1,')
            v.need((i==2 and not any(map(h,trace))) or (i==3 and not any(h(x[0]) for x in cycle)) or (i==6 and any(map(h,trace)) and any(x[2]=='@completion' for x in cycle)),'formula witness')
            witness={'prefix':prefix,'cycle':cycle,'classification':'reconstructed from original native product support'}
        # Construct only a SYNTHETIC append ledger, using observed per-source lists.
        # Original run never exported chronology; do not infer actual scheduler order.
        byexp=collections.defaultdict(collections.Counter);byact=collections.defaultdict(collections.Counter)
        for e,k in exp.items():byexp[e[0]][e]=k
        for e,k in act.items():byact[e[0]][e]=k
        blocks=[];partials=[]
        for src in sorted(P.values()):
            x=byact[src].copy();b=byexp[src]
            if not b:
                if not done:blocks.append((src,collections.Counter()))
                continue
            while x and not b-x:blocks.append((src,b.copy()));x.subtract(b);x=+x
            if x:partials.append((src,x))
        v.need(len(partials)<=int(done),'unexpected partial block');blocks+=partials
        v.need(len(blocks)==steps,'synthetic block count')
        r['STEP']=[];r['APPEND']=[];sizes=collections.Counter()
        for k,(src,block) in enumerate(blocks,1):
            d=sum(block.values());r['STEP'].append([str(k),*src,'false',str(sizes[src]),str(sizes[src]+d),str(done and k==steps).lower()]);sizes[src]+=d
            for (_,dst,rule),n in block.items():r['APPEND'].extend([[str(k),*dst,rule]]*n)
        stat=verify_expansions(r,P,exp,act,steps,done);fixtures[i]=(r,P,exp,act,steps,done)
        review.append({'formula':i,'verdict':not done,'states':len(P),'native_occurrences':sum(act.values()),'distinct_native_edges':len(act),'complete_states':len(reach),'complete_occurrences':sum(exp.values()),'unexpected_distinct':len(set(act)-set(exp)),'missing_distinct':len(set(exp)-set(act)),'excess_occurrences':sum((act-exp).values()),'steps':steps,'open':int(opened),'raw_result_states':int(rs),'raw_result_transitions':len(r['RT']),'log_sha256':v.sha(raw),'synthetic_ledger':stat,'witness':witness})

def reject(name,mutate,index=1):
    r,P,e,a,s,d=copy.deepcopy(fixtures[index]);mutate(r,P,e,a)
    try:verify_expansions(r,P,e,a,s,d)
    except ValueError as ex:print(name,'rejected',ex)
    else:raise RuntimeError('mutation survived '+name)
reject('missing step',lambda r,*_:r['STEP'].pop())
reject('wrong delta',lambda r,*_:r['STEP'][0].__setitem__(5,'999'))
reject('unexplained append',lambda r,*_:r['APPEND'].append(r['APPEND'][0][:]))
reject('missing append',lambda r,*_:r['APPEND'].pop())
reject('wrong rule',lambda r,*_:r['APPEND'][0].__setitem__(3,'hasLeader'))
reject('early stop',lambda r,*_:r['STEP'][0].__setitem__(6,'true'))
reject('closed append',lambda r,*_:r['STEP'][0].__setitem__(3,'true'))
reject('storage mismatch',lambda r,p,e,a:a.update([next(iter(a))]))
reject('negative stop missing',lambda r,*_:r['STEP'][-1].__setitem__(6,'false'),2)
print('9/9 ledger mutations rejected; synthetic ledgers only')
result={'archive_sha256':v.sha(archive.read_bytes()),'source_run':49284271350,'status':'ORIGINAL_FAILED_REVIEW_SYNTHETIC_LEDGER_PREFLIGHT','formulas':review,'ledger_mutations_rejected':9,'scope':'Live raw graph/product support independently checked; step ledgers synthetic, not native chronology; no qualification upgrade.'}
args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
for x in review:print({k:v for k,v in x.items() if k!='witness'})
