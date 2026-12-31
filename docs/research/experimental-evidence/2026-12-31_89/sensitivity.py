"""Supplemental offline controls. Never execute checkout or artifact source."""
import ast
from copy import deepcopy
import re
from review89 import HERE, Path, Counter, check, equal, hashlib, json, review, sha, sys, wire, zipfile

sys.path.insert(0,str(HERE.parent/'2026-12-30_88'))
from qualify import fault


def blob(raw):
    return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()


def literal(raw, name):
    node, = [n for n in ast.parse(raw).body if isinstance(n,ast.Assign)
             and isinstance(n.targets[0],ast.Name) and n.targets[0].id==name]
    return ast.literal_eval(node.value)


def inverse(raw, selector):
    imp, old, new = [literal(selector,k).encode() for k in ('IMPORT','OLD_BLOCK','NEW_BLOCK')]
    check(old not in raw, 'old block already present')
    equal([raw.count(imp),raw.count(new)],[1,1],'replacement counts')
    equal(blob(raw),literal(selector,'NEW_BLOB'),'input pin')
    restored=raw.replace(imp,b'').replace(new,old)
    equal(blob(restored),literal(selector,'OLD_BLOB'),'inverse pin')
    return restored


def source_checks(pins, selector, raw):
    equal(blob(pins),'56c24888c2f37eb4054b982492efd9e2479bcd7b','source dictionary')
    equal(blob(selector),'d6a42f4eec9ef76f3ac88bbe2d17b90566c168be','selector')
    saved=literal(pins,'PINNED_SOURCES')['audit_engine/semantic_audit/graph/analysis/traversal.py'].encode()
    check(saved==raw,'e46 versus saved bytes')
    equal(blob(raw),'76b32561681fbc2d65ede06e3d9a3fab984bda7c','mutation source')
    restored=inverse(saved,selector)
    equal(blob(restored),'48e136af7a14f1a3217d4202a6319c4b158912b1','restored source')
    return dict(raw=blob(raw),restored=blob(restored),bytes=len(raw))


def payload(old, candidate, info):
    (historical_name,record), = old['receipts']
    prior=record.get('production_receipt',record)
    (name,actual),(kind,calls)=candidate['receipts']
    equal(name,record.get('historical_property',historical_name),'property')
    check(kind=='binding_at_call' and calls,'call evidence')
    equal(sorted(prior),sorted(actual),'fields')
    check(prior['variant_id']!=actual['variant_id'],'variant')
    for field in sorted(prior):
        if field=='variant_id':
            continue
        if field=='receipts' and info['route']=='fault':
            fault(prior[field],actual[field],info)
        else:
            equal(prior[field],actual[field],field)


def classify(a,b):
    if a==b:
        return 'equal'
    def mask(s):
        return re.sub(r'0x[0-9a-f]{12}\b','HEX12',s)
    left,right=mask(a),mask(b)
    if left==right:
        return 'hexadecimal text'
    if re.sub(r'tblen=(\d+)>',lambda m:f'tblen={int(m[1])-1}>',left)==right:
        return 'traceback length'
    pattern=r'(?<=\{| )\d{15}(?=: [01])'
    if re.subn(pattern,'DECIMAL',left)==re.subn(pattern,'DECIMAL',right):
        return 'decimal keys'
    check('/e54/' in left and '/measured/' in right,'unclassified')
    return 'checkout path visible'


def summarize(path, cases):
    result=review(path)
    equal(sha((json.dumps(result,sort_keys=True,indent=1)+'\n').encode()),
          '0fbfd537c5a85b916a1f52d23e53e9ed18bbfc5245f0ddd13ee5884c66ec9067','report')
    equal(sha(cases),'c35fca1f50c259cc090030a070dc8922169a8dfc708bce0eb3c58d6eef5169a7','previous ledger')
    ledger=json.loads(cases)['rows']
    archive=zipfile.ZipFile(path)
    candidate=json.loads(archive.read('candidate.json'))
    diagnostics=Counter()
    negative=Counter()
    for epoch in ('e46','e54'):
        history=json.loads(archive.read(epoch+'.json'))
        for key, old in history['rows'].items():
            now=candidate['rows'][key]
            payload(old,now,ledger[key])
            for i,j in result['rows'][key]['long_offsets']:
                a,b=old['events'][i][3],now['events'][j][3]
                check(a==b and len(a)>1200,'long explanation')
            for i,j in result['rows'][key]['differing_offsets']:
                diagnostics[classify(old['events'][i][3],now['events'][j][3])]+=1
            for change in ('missing calls','altered reach','mislabelled property'):
                altered=deepcopy(now['receipts'])
                if change=='missing calls':
                    altered[1][1]=[]
                elif change=='altered reach':
                    altered[0][1]['reach']={'foreign':True}
                else:
                    altered[0][0]+='_substitution'
                try:
                    payload(old,dict(now,receipts=altered),ledger[key])
                except ValueError:
                    negative[change]+=1
                else:
                    raise ValueError([key,change])
    return dict(explanations=dict(diagnostics),offline_rejections=dict(negative))


if __name__=='__main__':
    archive,stage,epoch=map(Path,sys.argv[1:])
    tests=stage/'tests/structural_organization'
    summary=summarize(archive,(HERE.parent/'s187/cases.json').read_bytes())
    summary['source']=source_checks((tests/'_f2k6_historical_sources.py').read_bytes(),
        (tests/'test_f2i3a_selector_extraction.py').read_bytes(),
        (epoch/'audit_engine/semantic_audit/graph/analysis/traversal.py').read_bytes())
    print(json.dumps(summary,sort_keys=True,indent=1))
