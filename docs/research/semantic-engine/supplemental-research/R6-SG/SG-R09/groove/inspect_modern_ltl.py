#!/usr/bin/env python3
"""G03.4d post-native verification. Core projection adapted from pinned G03.4c comparator."""
from collections import Counter, defaultdict, deque
from pathlib import Path
import json, sys
from compare_modern_core import graph, dec, need, blob, tsv

HERE=Path(__file__).resolve().parent
PINS={
    'g034a-temporal-contract.json':'277b6d43dc660fb46e1abfe83c5d3b787f5fc392',
    'g034b-reference-summary.json':'2f957c022c29b332b880dbac98f1a9df37bf9b93',
    'g034b-reference-certificates.json':'ba155ce4f592ae75b1a167a000091401002002be',
    'modern-reachable-states.tsv':'f4d9b4a7326cc3d37a65a855233656d8bd11fa90',
    'modern-reachable-actions.tsv':'91f74937e9d296bde24142bdc0868f638d967ad7',
    'modern-reachable-support.tsv':'c68692a4c9edaa78fb8644dd4d9c984a67f51817',
    'modern-reachable-properties.tsv':'930ff557f5e2dbb4035be7659214ddf70f14e634',
    'modern-reachable-completion.tsv':'7d362ef862ce3152d97277021307be348a9f6919'}
def pinned():
    data={}
    for p,h in PINS.items():
        raw=(HERE/p).read_bytes();need(blob(raw)==h,'reference blob '+p);data[p]=raw.decode('utf-8')
    return data

def unique(rows,key,label):
    out={}
    for r in rows:
        k=key(r);need(k not in out,'duplicate '+label);out[k]=r
    return out

def exact_set(observed,expected,label):
    need(len(observed)==len(set(observed)),label+' duplicate state')
    missing=sorted(set(expected)-set(observed));extra=sorted(set(observed)-set(expected))
    return {'match':not missing and not extra,'missing':missing,'extra':extra}

def core(log,data):
    rows=defaultdict(list)
    for line in log.splitlines():
        a=line.split('\t');rows[a[0]].append(a[1:])
    need(len(rows['LTL_BEGIN'])==len(rows['LTL_END'])==len(rows['STOP'])==1,'native complete markers')
    root,n,e=rows['LTL_BEGIN'][0]
    stop=rows['STOP'][0];need(stop[:5]==['false','false','0','0','0'] and stop[5:9]==[n,e,n,e],'native stop/closure')
    need(rows['LTL_END']==[[n,e,'0',n,e]],'native final inventory')
    st=unique(rows['S'],lambda x:x[0],'state')
    need(len(st)==int(n) and root in st,'state census')
    need(all(r[1:8]==['true','true','true','false','false','false','false'] and r[-1]=='false' for r in st.values()),'state closure flags')
    ctl={tuple(r[9:15]) for r in st.values()}
    need(len(ctl)==2 and len({(c[0],c[2]) for c in ctl})==1 and all(dec(v)=='[]' for c in ctl for v in c[-2:]),'control projection')
    need(all(('final' in dec(r[12]))==(r[8]=='true') for r in st.values()),'control final classification')
    ns=defaultdict(list);es=defaultdict(list)
    for r in rows['N']:ns[tuple(r[:2])].append(r[2:])
    for r in rows['E']:es[tuple(r[:2])].append(r[2:])
    gs={}
    for scope,i,nc,ec,ok,_ in rows['GRAPH']:
        k=(scope,i);need(scope=='state' and i not in gs and ok=='true' and len(ns[k])==int(nc) and len(es[k])==int(ec),'typed graph inventory')
        gs[i]=graph(ns[k],es[k])
    need(set(gs)==set(st) and set(ns)==set(es)=={('state',s) for s in st},'graph coverage')
    keys={i:g[0] for i,g in gs.items()};need(len(set(keys.values()))==len(keys),'canonical key bijection')
    refstates={r.split('\t')[0]:r.split('\t')[:5] for r in data['modern-reachable-states.tsv'].splitlines()}
    need(set(keys.values())==set(refstates) and keys[root]=='1234|0|0000','frozen carrier/root')
    seen=unique(rows['DISCOVER'],lambda r:r[0],'listener state')
    need(len(seen)==len(st) and Counter(r[1] for r in seen.values())==Counter(st.keys()),'listener state identity')
    events=unique(rows['EVENT'],lambda r:r[0],'listener event')
    trans=unique(rows['T'],lambda r:r[0],'transition')
    need(len(trans)==int(e) and Counter(tuple(r[1:]) for r in events.values())==Counter((r[1],r[2],r[3],r[5]) for r in trans.values()),'listener occurrence census')
    mn=defaultdict(list);mv=defaultdict(list);me=defaultdict(list)
    for tag,d in [('MN',mn),('MV',mv),('ME',me)]:
        for r in rows[tag]:d[tuple(r[:3])].append(r[3:])
    maps=unique(rows['MAP'],lambda r:tuple(r[:3]),'map')
    need(set(maps)=={('transition',t,'proof') for t in trans},'proof coverage')
    need((set(mn)|set(me)|set(mv))<=set(maps),'foreign map rows')
    actions=[];props=[];adj=defaultdict(set)
    for tid,(_,s,t,r,prop,role) in trans.items():
        need(s in keys and t in keys,'transition endpoints')
        k=('transition',tid,'proof');decl=maps[k]
        need(decl[3:] == ['true',str(len(mn[k])),str(len(me[k]))],'map cardinality')
        _,p,m,_,typ,attrs,values=gs[s]
        match={rk:(hid,dec(ty)) for rk,hid,ty in mn[k]}
        need(len(match)==len(mn[k]),'duplicate rule node')
        for rk,(hid,ty) in match.items():
            if hid in typ:need(typ[hid]==ty,'rule image type')
            else:need(rk=='6' and ty=='bool' and mv[k]==[[rk,hid,'Ym9vbA==','dHJ1ZQ==','true','dHJ1ZQ==','dHJ1ZQ==']],'guard evidence')
        hostedges={(no,a,dec(l),b) for no,a,_,l,b in es['state',s]}
        for no,a,l,b,hno,u,hl,v in me[k]:
            need(a in match and b in match and (hno,u,dec(hl),v) in hostedges and match[a][0]==u and match[b][0]==v and dec(l)==dec(hl),'match edge incidence/label')
        if prop=='true':
            need(role=='FLAG' and s==t and r in {'hasLeader','hasMsg','twoLeaders'},'property role')
            need(r!='twoLeaders' and set(match)=={'0'},'property proof signature')
            h=match['0'][0]
            need((r=='hasLeader' and h in p and gs[s][3][0]==1 and p[h]==min(p.values())) or (r=='hasMsg' and h in m),'property representative')
            props.append((keys[s],r,keys[t]));continue
        need(prop=='false' and role=='BINARY','transformer role')
        if r=='create-msg':
            need(set(match)=={'1','4'} and p[match['1'][0]]==values[match['4'][0]],'creator binding')
            b=[p[match['1'][0]]]
        elif r=='del-proc':
            need(set(match)=={'0','1','2'},'deletion binding')
            b=[p[match[j][0]] for j in ('0','1','2')]
        else:
            need(r in {'forward','discard','leader'} and set(match)=={'0','1','2','3','4','6'},'message binding')
            b=[p[match['0'][0]],m[match['1'][0]],p[match['2'][0]]]
            need(values[match['3'][0]]==b[1] and values[match['4'][0]]==b[2] and {'forward':b[1]<b[2],'discard':b[1]>b[2],'leader':b[1]==b[2]}[r],'numeric guard')
        actions.append((keys[s],r,','.join(map(str,b)),keys[t]));adj[s].add(t)
    need(tsv(actions)==data['modern-reachable-actions.tsv'].encode(),'exact transformer occurrence relation')
    need(tsv(set((s,r,t) for s,r,b,t in actions))==data['modern-reachable-support.tsv'].encode(),'exact transformer support')
    need(tsv(props)==data['modern-reachable-properties.tsv'].encode(),'exact property relation')
    dead={s for s in st if not adj[s]}
    need(dead=={s for s,r in st.items() if r[8]=='true'},'final/deadlock identity')
    need(tsv((keys[s],'deadlock-completion',keys[s]) for s in dead)==data['modern-reachable-completion.tsv'].encode(),'completion domain')
    depths={root:0};queue=deque([root])
    while queue:
        s=queue.popleft()
        for t in adj[s]:
            if t not in depths:depths[t]=depths[s]+1;queue.append(t)
    need(set(depths)==set(st),'transformer reachability')
    need(all([keys[s],*(str(v) for v in gs[s][3]),str(depths[s])]==refstates[keys[s]] for s in st),'state property/depth projection')
    return rows,keys,gs,trans,root,dead

from collections import Counter
import re
ATOMS=('hasLeader','hasMsg','twoLeaders')
PRODUCT_CAP=50000
EDGE_CAP=500000

def valuation(g):return sum(1<<i for i,n in enumerate(g[3]) if n)
def guard_mask(label):
    # Scoped literal vocabulary has disjoint names. Native BuchiLabel.computeText
    # fails to advance its first-literal flag, producing concatenated literals.
    # Accept both the observed concatenated and documented comma forms, never
    # infer a guard from its exported mask. Consume every character.
    need('/[' in label and label.endswith(']'),'Buchi label format')
    body=label.rsplit('/[',1)[1][:-1]
    atom_pattern=r'!?(?:hasLeader|hasMsg|twoLeaders)(?:\(\))?'
    if not body:
        literals=[]
    elif ',' in body:
        literals=body.split(',')
        need(all(re.fullmatch(atom_pattern,l) for l in literals),'unsupported guard literal sequence '+body)
    else:
        literals=re.findall(atom_pattern,body)
        need(''.join(literals)==body,'unsupported guard literal sequence '+body)
    parsed=[]
    for lit in literals:
        neg=lit.startswith('!');a=lit[1:] if neg else lit
        if a.endswith('()'):a=a[:-2]
        parsed.append((ATOMS.index(a),neg))
    return sum(1<<v for v in range(8) if all(bool(v&(1<<i))!=neg for i,neg in parsed))

def reachable(root,edges):
    seen={root};q=[root]
    for s in q:
        for t,e in edges.get(s,[]):
            if t not in seen:
                need(len(seen)<PRODUCT_CAP,'product state cap')
                seen.add(t);q.append(t)
    return seen

def scc(nodes,edges):
    adj={s:[t for t,e in edges.get(s,[]) if t in nodes] for s in nodes}
    rev={s:[] for s in nodes}
    for s,ts in adj.items():
        for t in ts:rev[t].append(s)
    seen=set();order=[]
    for s in sorted(nodes):
        if s in seen:continue
        seen.add(s);stack=[(s,iter(adj[s]))]
        while stack:
            u,it=stack[-1]
            t=next(it,None)
            if t is None:order.append(u);stack.pop()
            elif t not in seen:seen.add(t);stack.append((t,iter(adj[t])))
    seen.clear()
    result=[]
    for s in reversed(order):
        if s in seen:continue
        q=[s];seen.add(s)
        for u in q:
            for t in rev[u]:
                if t not in seen:seen.add(t);q.append(t)
        result.append(set(q))
    need(sum(map(len,result))==len(nodes),'SCC coverage')
    return result

def path(root,goal,edges,allowed):
    q=[root];prev={root:None}
    for u in q:
        if goal(u):
            p=[]
            while prev[u] is not None:
                s,e=prev[u];p.append((s,u,e));u=s
            return list(reversed(p))
        for t,e in edges.get(u,[]):
            if t in allowed and t not in prev:prev[t]=(u,e);q.append(t)
    return None

def accepting_lasso(root,edges,accept):
    nodes=reachable(root,edges)
    cs=scc(nodes,edges)
    good=[]
    for c in cs:
        if not (c&accept):continue
        if len(c)>1 or any(t==s for s in c for t,e in edges.get(s,[])):good.append(c)
    if not good:return None,len(cs),0
    c=good[0];a=min(c&accept)
    p=path(root,lambda x:x==a,edges,nodes);need(p is not None,'accepting prefix')
    for t,e in edges.get(a,[]):
        if t in c:
            back=path(t,lambda x:x==a,edges,c)
            if back is not None:return {'prefix':p,'cycle':[(a,t,e),*back]},len(cs),len(good)
    raise ValueError('accepting SCC without cycle')

def evaluate_lasso(ast,values,cycle_start):
    need(values and 0<=cycle_start<len(values),'lasso positions')
    n=len(values);nxt=[*range(1,n),cycle_start]
    def calc(f):
        if isinstance(f,bool):return [f]*n
        if isinstance(f,str):return [bool(v&(1<<ATOMS.index(f))) for v in values]
        op=f[0];a=calc(f[1]);b=calc(f[2]) if len(f)==3 else None
        if op=='not':return [not x for x in a]
        if op=='and':return [x and y for x,y in zip(a,b)]
        if op=='or':return [x or y for x,y in zip(a,b)]
        if op=='X':return [a[j] for j in nxt]
        need(op in {'F','G'},'unsupported formula AST')
        z=[op=='G']*n
        for _ in range(n+1):
            v=[(a[i] or z[j]) if op=='F' else (a[i] and z[j]) for i,j in enumerate(nxt)]
            if v==z:return v
            z=v
        raise ValueError('lasso fixed point')
    return calc(ast)[0]

def check_graph_word(prefix,cycle,root,trans,dead,gs,ast):
    cur=root;values=[]
    for e in prefix:
        need(e in trans and trans[e][1]==cur and trans[e][5]=='BINARY','native prefix occurrence')
        values.append(valuation(gs[cur]));cur=trans[e][2]
    start=cur
    if not cycle:
        need(cur in dead,'empty cycle not at final deadlock')
        cycle=['C']
    for e in cycle:
        values.append(valuation(gs[cur]))
        if e=='C':need(cur in dead,'completion outside deadlock')
        else:
            need(e in trans and trans[e][1]==cur and trans[e][5]=='BINARY','native cycle occurrence')
            cur=trans[e][2]
    need(cur==start,'graph lasso not closed')
    return cycle,evaluate_lasso(ast,values,len(prefix))

def lift_word(proot,observed,prefix,cycle,accept):
    # Product of the recorded native product graph with word positions.
    word=prefix+cycle;need(word and cycle,'word cycle')
    start=(proot,0);edges={};q=[start];seen={start}
    for s,i in q:
        j=i+1 if i+1<len(word) else len(prefix)
        es=[((t,j),e) for t,e in observed.get(s,[]) if e==word[i]]
        edges[s,i]=es
        for t,e in es:
            if t not in seen:
                need(len(seen)<PRODUCT_CAP,'word lift cap')
                seen.add(t);q.append(t)
    acc={v for v in seen if v[0] in accept}
    return accepting_lasso(start,edges,acc)[0]

def compare_product(root,broot,bs,be,gs,trans,dead):
    sysout=defaultdict(list)
    for e,r in trans.items():
        if r[5]=='BINARY':sysout[r[1]].append((r[2],e))
    for s in dead:sysout[s].append((s,'C'))
    outb=defaultdict(list)
    for s,t,mask,label in be:outb[s].append((t,mask))
    proot=root+':'+broot
    q=[proot];seen={proot};out={};count=0
    for p in q:
        s,b=p.split(':');v=valuation(gs[s]);es=set()
        for t,mask in outb[b]:
            if mask&(1<<v):
                for u,e in sysout[s]:es.add((u+':'+t,e))
        out[p]=sorted(es)
        count+=len(es);need(count<=EDGE_CAP,'full product edge cap')
        for t,e in out[p]:
            if t not in seen:need(len(seen)<PRODUCT_CAP,'full product state cap');seen.add(t);q.append(t)
    accept={p for p in seen if bs[p.split(':')[1]]}
    return proot,seen,out,accept

def check_source_asts(raw,negated):
    need(bool(raw) and negated=='NOT('+raw+')','negated source AST mismatch')

def inspect_formula(id,f,ast,expected,rows,keys,gs,trans,root,dead):
    def group(tag):return [r[1:] for r in rows[tag] if r[0]==id]
    fr=group('LTL_FORMULA');need(len(fr)==1 and dec(fr[0][0])==f,'formula input')
    aa=group('LTL_AST');need(len(aa)==1 and len(aa[0])==2,'native AST')
    check_source_asts(*(dec(x) for x in aa[0]))
    br=group('P_ROOT');need(len(br)==1,'product root')
    proot=br[0][0];need(proot.split(':')[0]==root,'product graph root')
    bs={k:v=='true' for k,v in group('B_NODE')};need(len(bs)==len(group('B_NODE')),'Buchi identity')
    be=[]
    for s,t,mask,l in group('B_EDGE'):
        mask=int(mask);label=dec(l)
        need(s in bs and t in bs and mask==guard_mask(label),'Buchi guard truth table')
        be.append((s,t,mask,label))
    need(len(be)==len(set(be)) and proot.split(':')[1] in bs,'Buchi edge identity')
    fullroot,fullnodes,full,accept=compare_product(root,proot.split(':')[1],bs,be,gs,trans,dead)
    witness,components,accepting=accepting_lasso(fullroot,full,accept)
    fullvalue=witness is None
    if witness:
        prefix=[e for s,t,e in witness['prefix']];cycle=[e for s,t,e in witness['cycle']]
        # Product prefix may contain explicit completion before cycle.
        values=[valuation(gs[s.split(':')[0]]) for s,t,e in witness['prefix']+witness['cycle']]
        need(not evaluate_lasso(ast,values,len(prefix)),'full-product witness does not violate formula')
    pn=unique(group('P_NODE'),lambda r:r[0],'product node')
    need(proot in pn and set(pn)<=fullnodes,'native product node scope')
    observed=defaultdict(list);raw=Counter()
    for s,t,e in group('P_EDGE'):
        need(s in pn and t in pn and (t,e) in full[s],'native product edge not enabled')
        raw[s,t,e]+=1;observed[s].append((t,e))
    need(reachable(proot,observed)==set(pn),'native product reachability')
    missing_closed=[]
    for p,r in pn.items():
        need(r[1] in {'true','false'} and (r[3]=='true')==(p in accept),'native product status')
        if r[1]=='true':
            missing=set(full[p])-set(observed[p])
            if missing:missing_closed.append([p,sorted(missing)])
    counts=group('P_CENSUS');need(len(counts)==1,'product census')
    n,closed,raw_edge_count,retained,opened,hasnext,interrupted=counts[0]
    need(int(n)==int(retained)==len(pn) and int(closed)==sum(r[1]=='true' for r in pn.values()) and int(opened)==len(pn)-int(closed) and int(raw_edge_count)==sum(raw.values()),'native product census')
    exp=group('EXPAND');last={};repeat=0;added=0
    for p,k,b,a in exp:
        need(p in pn,'expanded foreign product state')
        k,b,a=map(int,(k,b,a));prev=last.get(p,(0,0))
        need(k==prev[0]+1 and b==prev[1] and a>=b,'expansion accounting')
        if k>1:repeat+=1;added+=a-b
        last[p]=(k,a)
    need(all(int(r[4])==last.get(p,(0,0))[0] and len(observed[p])==last.get(p,(0,0))[1] for p,r in pn.items()),'expansion/export correspondence')
    run=group('LTL_RUN');res=group('LTL_RESULT');err=group('LTL_EXPORT_ERROR')
    returned=len(run)==1 and run[0]==['RETURNED'] and not err
    nativevalue=None;projection=None;lift=None;native_error=None
    if len(res)==1:
        empty,ns,ne,haslasso,msg=res[0]
        nativevalue=empty=='true'
        if haslasso=='true':
            parts=defaultdict(list)
            for phase,i,e in group('LASSO'):parts[phase].append((int(i),e))
            need(set(parts)<={'prefix','cycle'},'lasso phase')
            for phase,v in parts.items():need([i for i,e in sorted(v)]==list(range(len(v))),'lasso indices')
            prefix=[e for i,e in sorted(parts['prefix'])];cycle=[e for i,e in sorted(parts['cycle'])]
            try:
                completed,value=check_graph_word(prefix,cycle,root,trans,dead,gs,ast)
                lift=lift_word(proot,observed,prefix,completed,accept)
                projection={'prefix':prefix,'cycle':cycle,'explicit_cycle':completed,'formula_value':value,'accepting_lift':lift}
            except (ValueError,KeyError) as ex:native_error=str(ex)
        else:need(not group('LASSO'),'orphan native lasso')
    else:native_error='missing or duplicate native result'
    fullmatch=fullvalue==expected
    if not returned:disposition='NATIVE_EXECUTION_OR_EXPORT_FAILURE'
    elif not fullmatch:disposition='NATIVE_BUCHI_REFERENCE_DIVERGENCE'
    elif nativevalue!=expected:disposition='NATIVE_VERDICT_DIVERGENCE'
    elif nativevalue:
        disposition='QUALIFIED_POSITIVE' if int(opened)==0 and hasnext=='false' and interrupted=='false' and set(pn)==fullnodes and not missing_closed else 'UNQUALIFIED_POSITIVE_PRODUCT_INCOMPLETE'
    else:
        disposition='QUALIFIED_NEGATIVE' if projection and not projection['formula_value'] and lift is not None and interrupted=='false' and not missing_closed else 'UNQUALIFIED_NEGATIVE_WITNESS'
    return {'id':id,'formula':f,'reference':expected,'native':nativevalue,'disposition':disposition,'full_product':{'states':len(fullnodes),'support':sum(map(len,full.values())),'sccs':components,'accepting_sccs':accepting,'value':fullvalue,'witness':witness},'native_product':{'states':len(pn),'closed':int(closed),'open':int(opened),'raw_edges':int(raw_edge_count),'support':len(raw),'duplicate_excess':sum(raw.values())-len(raw),'repeated_expansions':repeat,'edges_appended_on_repeats':added,'missing_closed_support':missing_closed,'has_next':hasnext,'interrupted':interrupted},'native_projection':projection,'native_error':native_error,'native_run':run,'export_errors':err,'raw_ast':dec(aa[0][0]),'negated_source_ast':dec(aa[0][1])}

def verify(log,data):
    rows,keys,gs,trans,root,dead=core(log,data)
    m=json.loads(data['g034a-temporal-contract.json']);cert=json.loads(data['g034b-reference-certificates.json'])
    fs=[(f['id'],f['text'],f['ast'],next(r['initial'] for r in cert['ltl'] if r['id']==f['id'] and r['profile']=='T')) for f in m['formulas'] if f['logic']=='LTL' and not f['derived_atoms']]
    # Additional terminal/acceptance diagnostic: G !H false since reachable H exists and T total.
    need(any(g[3][0] for g in gs.values()),'diagnostic reachable election')
    fs.append(('DX-LTL-01','G !hasLeader',['G',['not','hasLeader']],False))
    # GF(H or M) can fail only through a recurrent cycle with neither atom.
    # In this exact graph such a cycle must be the empty-carrier completion.
    noobs={s for s,g in gs.items() if not (g[3][0] or g[3][1])}
    noedges=defaultdict(list)
    for e,r in trans.items():
        if r[5]=='BINARY' and r[1] in noobs and r[2] in noobs:noedges[r[1]].append((r[2],e))
    for s in dead&noobs:noedges[s].append((s,'C'))
    recurrent=set().union(*(c for c in scc(noobs,noedges) if len(c)>1 or any(t==s for s in c for t,e in noedges[s])))
    need({keys[s] for s in recurrent}=={'-|0|0000'},'terminal discriminator recurrence')
    fs.append(('DX-LTL-02','GF (hasLeader | hasMsg)',['G',['F',['or','hasLeader','hasMsg']]],False))
    need(len(fs)==7 and {r[0] for r in rows['LTL_FORMULA']}=={f[0] for f in fs},'formula coverage')
    result=[]
    for id,f,ast,expected in fs:
        try:result.append(inspect_formula(id,f,ast,expected,rows,keys,gs,trans,root,dead))
        except (ValueError,KeyError,IndexError,TypeError) as e:
            result.append({'id':id,'formula':f,'reference':expected,'disposition':'EVIDENCE_REVIEW_REQUIRED','error':str(e)})
    fix=unique(rows['FIXTURE'],lambda r:r[0],'fixture')
    need(set(fix)=={'different-target','append-identical','null-equals','null-next','null-closed-lookup'},'fixture coverage')
    # Fixture failures are expected source-derived capability exclusions, not conformance passes.
    dt=fix['different-target']
    need(len(dt)==7 and all(v in {'true','false'} for v in [dt[1],dt[2],dt[5],dt[6]]),'equality fixture fields')
    prediction={
        'different-target':dt[1:3]==['true','true'] and int(dt[3])!=int(dt[4]) and dt[5:]==['true','false'],
        'append-identical':fix['append-identical'][1:]==['2']}
    for name in ('null-equals','null-next','null-closed-lookup'):
        prediction[name]=fix[name][1:]==['EXCEPTION','java.lang.NullPointerException']
    fixture_dispositions={k:('SOURCE_PREDICTION_CONFIRMED_CAPABILITY_EXCLUSION' if v else 'SOURCE_PREDICTION_DELTA_REVIEW') for k,v in prediction.items()}
    qualified=sum(r['disposition'].startswith('QUALIFIED_') for r in result[:5])
    return {'status':'PASS_SCOPED_NATIVE_LTL_PENDING_ARTIFACT_REVIEW' if qualified==5 and all(r['disposition'].startswith('QUALIFIED_') for r in result[5:]) and all(prediction.values()) else 'REVIEW_NATIVE_LTL_DISCREPANCY','qualified_primary':qualified,'primary':5,'diagnostics':2,'cells':result,'fixtures':fix,'fixture_dispositions':fixture_dispositions,'state_keys':len(keys),'transformer_occurrences':sum(r[5]=='BINARY' for r in trans.values()),'property_occurrences':sum(r[5]=='FLAG' for r in trans.values()),'scope':'Closed GTS direct LTLStrategy and actual automaton; independent full product and lift of native projected witness, not extraction of original search-stack trail; fixture results separate.'}

if __name__=='__main__':
    result=verify(Path(sys.argv[1]).read_text(),pinned())
    Path(sys.argv[2]).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps({**result,'cells':[{k:v for k,v in r.items() if k not in {'native_projection','full_product'}} for r in result['cells']]},indent=2,sort_keys=True))
    raise SystemExit(0 if result['status'].startswith('PASS_') else 1)
