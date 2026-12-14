import json,zipfile,collections,base64,sys
from pathlib import Path
import verify_g024c as v, verify_g024d as l
archive=Path(sys.argv[1]); z=zipfile.ZipFile(archive);rec=json.loads(z.read('ltl-receipt.json'));assert v.sha(archive.read_bytes())=='f3036229f5efe0be79ff8fcf1921271b5f4fd3f08669bc549d6c426dfbf746dd';assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==30;assert z.read('grammar-before.json')==z.read('grammar-after.json')
review=[]
for i in range(1,7):
 raw=z.read(f'ltl-{i}.log');host=json.loads(z.read(f'ltl-{i}.json'));assert host==rec['formulas'][i-1] and v.sha(raw)==host['log_sha256'];r=v.records(raw);P,start,S,A,L,adj,roles=v.validate_graph(r,True);assert roles=={'BINARY':806,'FLAG':358} and r['COMPLETE']==[['LIVE_GTS']];assert r['FORMULA']==[[str(i),base64.b64encode(l.FORMS[i-1].encode()).decode()]] and len(r['MESSAGE'])==1
 ne={(a,b,rule,role) for a,b,rule,prop,role,label in r['T']};assert all((a,b,rule,role) in ne for _,a,b,rule,role in r['RT']);model=[(a,b,rule) for a,b,rule,prop,role,label in r['T'] if role=='BINARY'];by={s for s,_,_ in model};model.extend((s,s,'@completion') for s in P if s not in by);assert len(model)==807
 labels={atom:{s for s,x in P.items() if x in val} for atom,val in L.items()};verdict,lasso,prod,stats=l.verify_product(r,set(P),start,model,labels,i);w=l.check_lasso(lasso,prod,P,i) if lasso else None
 assert verdict==host['verdict']==host['reference'] and stats==host['stats'] and w==host['native_product_lasso'] and v.dec(r['MESSAGE'][0][0])==host['native_message']
 steps=r['STEP'];repeat=collections.Counter();visited=set()
 for seq,s,b,closed,before,after,stop in steps:
  if int(after)>int(before) and (s,b) in visited and closed=='false':repeat[(s,b)]+=1
  visited.add((s,b))
 assert sum(repeat.values())==stats['expansion_audit']['repeated_nonempty_expansion_blocks'];assert len(r['APPEND'])==stats['native_product_edges'];assert len(steps)==stats['native_steps']
 if w:
  edges=w['prefix']+w['cycle'];assert edges[0]['product_source']==r['PRODUCT'][0][0] and all(a['product_target']==b['product_source'] for a,b in zip(edges,edges[1:]));assert w['cycle'][0]['product_source']==w['cycle'][-1]['product_target'];assert any(e['buchi_source'] in stats['accepting_locations'] for e in w['cycle'])
 review.append({'index':i,'verdict':verdict,'log_sha256':v.sha(raw),'states':stats['native_product_states'],'open':stats['native_open'],'complete_states':stats['complete_product_states'],'complete_edges':stats['complete_product_edges'],'guards':stats['guard_receipts'],'steps':len(steps),'appends':len(r['APPEND']),'distinct_edges':stats['expansion_audit']['distinct_product_edges'],'excess':stats['expansion_audit']['excess_over_single_expansion'],'repeated_blocks':sum(repeat.values()),'repeated_sources':len(repeat),'max_repeats':max(repeat.values(),default=0),'rs':len(r['RS']),'rt':len(r['RT']),'prefix':len(w['prefix']) if w else None,'cycle':len(w['cycle']) if w else None,'completion_in_cycle':any(e['rule']=='@completion' for e in w['cycle']) if w else False,'completion_in_rt':any(x[3]=='@completion' for x in r['RT'])})
 print(review[-1])
for c in rec['cli']:assert v.sha(z.read('cli-'+c['probe']+'.log'))==c['log_sha256']
result={'status':'PASS_LOCAL_ARTIFACT_REVIEW_SCOPED','source_run':49294865192,'archive_sha256':v.sha(archive.read_bytes()),'archive_bytes':archive.stat().st_size,'zip_entries':30,'grammar_unchanged':True,'hosted_receipt_sha256':v.sha(z.read('ltl-receipt.json')),'hosted_receipt_git_blob':v.git_blob(z.read('ltl-receipt.json')),'local_reexecution_scope':'exact graph, product, expansion and lasso functions; frozen files checked on host, not locally','formulas':review,'cli':rec['cli']}
Path(sys.argv[2]).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(result['hosted_receipt_sha256'],result['hosted_receipt_git_blob']);print('totals',sum(x['steps'] for x in review),sum(x['appends'] for x in review),sum(x['excess'] for x in review),sum(x['repeated_blocks'] for x in review),sum(x['guards'] for x in review))
