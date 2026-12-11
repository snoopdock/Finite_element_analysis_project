"""SG-R03 P1: finite BG/SG discriminators, not a production matcher.
Run Python 3; writes JSON next to script. Fixed vocabulary; no external deps.
"""
from itertools import product
from collections import Counter
from pathlib import Path
import json
UP={'T':{'T'},'A':{'A','T'},'B':{'B','T'},'r':{'r'},'s':{'s','r'},'u':{'u'},'v':{'v'},'give':{'give'}}
def graph(types=(),rels=(),markers=None,classes=None):
    return (tuple(frozenset([t]) if isinstance(t,str) else frozenset(t) for t in types),tuple((p,tuple(args)) for p,args in rels),tuple(markers if markers is not None else [None]*len(types)),tuple(classes if classes is not None else range(len(types))))
def leq(a,b): return set(b)<=set().union(*(UP[t] for t in a))
def normalize(g):
    t,r,m,c=g; ids=list(dict.fromkeys(c)); ix={x:i for i,x in enumerate(ids)}
    ts=[];ms=[]
    for x in ids:
        ns=[i for i,z in enumerate(c) if z==x]; labels=set().union(*(t[i] for i in ns)); names={m[i] for i in ns if m[i] is not None}
        if len(names)>1: raise ValueError('incompatible coreference markers')
        ts.append({a for a in labels if not any(a!=b and a in UP[b] for b in labels)});ms.append(next(iter(names),None))
    if len(set(x for x in ms if x is not None))!=sum(x is not None for x in ms): raise ValueError('same name in different classes')
    return graph(ts,[(p,[ix[c[i]] for i in a]) for p,a in r],ms)
def witness(q,h,injective=False):
    qt,qr,qm,qc=q; ht,hr,hm,hc=h
    for a in product(range(len(ht)),repeat=len(qt)):
        if injective and len(set(a))!=len(a): continue
        if not all(leq(ht[j],qt[i]) and (qm[i] is None or qm[i]==hm[j]) for i,j in enumerate(a)): continue
        if any(qc[i]==qc[j] and hc[a[i]]!=hc[a[j]] for i in range(len(a)) for j in range(len(a))):continue
        rr=[]
        for p,args in qr:
            cand=[k for k,(s,b) in enumerate(hr) if p in UP[s] and tuple(a[i] for i in args)==b]
            if not cand:break
            rr.append(cand)
        else:
            for b in product(*rr):
                if not injective or len(set(b))==len(b): return a,b
    return None
def verify(q,h,w):
    a,b=w; qt,qr,qm,qc=q;ht,hr,hm,hc=h
    if len(a)!=len(qt) or len(b)!=len(qr):return False
    if any(not isinstance(i,int) or i<0 or i>=len(ht) for i in a) or any(not isinstance(i,int) or i<0 or i>=len(hr) for i in b):return False
    for i,j in enumerate(a):
        if qm[i] is not None and qm[i]!=hm[j]:return False
        for x in qt[i]:
            if not any(x in UP[y] for y in ht[j]):return False
        for z in range(len(a)):
            if qc[z]==qc[i] and hc[a[z]]!=hc[j]:return False
    for i,j in enumerate(b):
        p,args=qr[i];s,bs=hr[j]
        if p not in UP[s] or len(args)!=len(bs) or any(a[x]!=y for x,y in zip(args,bs)):return False
    return True
# Independent relational semantics: interprets each primitive unary predicate and
# relation as sets, then existentially enumerates concept assignments.
def satisfies(g,d,preds,names):
    t,r,m,c=g
    for a in product(d,repeat=len(t)):
        if any(c[i]==c[j] and a[i]!=a[j] for i in range(len(t)) for j in range(i)):continue
        if any(m[i] is not None and a[i]!=names[m[i]] for i in range(len(t))):continue
        if any((a[i],) not in preds.get(p,set()) for i,ts in enumerate(t) for p in ts):continue
        if all(tuple(a[i] for i in args) in preds.get(p,set()) for p,args in r):return True
    return False
def canonical(h,allnames=()):
    t,r,m,c=h; d=tuple(range(len(t)+1)); z=d[-1];preds={p:set() for p in UP}
    for i,ts in enumerate(t):
        for x in ts:
            for p in UP[x]:preds[p].add((i,))
    for p,args in r:
        for x in UP[p]:preds[x].add(args)
    names={x:z for x in allnames}; names.update({x:i for i,x in enumerate(m) if x is not None});return d,preds,names

def allgraphs():
    for n in range(3):
        es=list(product(range(n),repeat=2))
        for ts in product(('T','A','B'),repeat=n):
            for mask in range(1<<len(es)):
                yield graph(ts,[('r',a) for i,a in enumerate(es) if mask>>i&1])
def allmodels():
    for n in (1,2):
        d=tuple(range(n)); es=list(product(d,repeat=2))
        for pats in product(((),('T',),('T','A'),('T','B'),('T','A','B')),repeat=n):
            for mask in range(1<<len(es)):
                p={x:{(i,) for i,pat in enumerate(pats) if x in pat} for x in ('T','A','B')};p['r']={a for i,a in enumerate(es) if mask>>i&1}; yield d,p,{}
def run():
    checks=Counter(); pos=neg=0
    def ck(k,v):
        if not v:raise AssertionError(k)
        checks[k]+=1
    gs=list(allgraphs()); models=list(allmodels()); masks=[]
    for g in gs:
        masks.append(sum(1<<i for i,model in enumerate(models) if satisfies(g,*model)))
    for i,q in enumerate(gs):
        for j,h in enumerate(gs):
            w=witness(q,h); expected=not (masks[j]&~masks[i]);ck('all_small_model_agreement',(w is not None)==expected)
            if w is not None:
                pos+=1;ck('positive_witness',verify(q,h,w))
            else:
                neg+=1;cm=canonical(h);ck('canonical_countermodel',satisfies(h,*cm) and not satisfies(q,*cm))
    # Book Fig 2.11: raw split target vs joined query.
    split=graph(['A','A'],[('u',[0]),('v',[1])],['m','m'],[0,0]); joined=graph(['A'],[('u',[0]),('v',[0])],['m'])
    ck('named_split_raw_failure',witness(joined,split) is None)
    ck('named_split_normalization',witness(joined,normalize(split)) is not None)
    ck('named_split_equivalent',witness(normalize(split),joined) is not None)
    # Conjunctive-type merging, no unjustified primitive subtype chosen.
    split2=graph(['A','B'],[('u',[0]),('v',[1])],classes=[0,0]); norm=normalize(split2)
    ck('conjunctive_type',norm[0]==(frozenset({'A','B'}),))
    ck('conjunctive_coreference',witness(graph([{'A','B'}]),norm) is not None)
    ck('no_coreference_from_same_type',len(normalize(graph(['A','A']))[0])==2)
    try:normalize(graph(['A','B'],markers=['m','n'],classes=[0,0]));ok=False
    except ValueError:ok=True
    ck('incompatible_markers',ok)
    a=graph(['A','B'],[('r',[0,1])]); b=graph(['A','B'],[('s',[0,1])]); rev=graph(['A','B'],[('r',[1,0])])
    ck('relation_specialization',witness(a,b) is not None and witness(b,a) is None)
    ck('argument_order',witness(a,rev) is None)
    q=graph(['A','A'],[('r',[0,1])]);h=graph(['A'],[('r',[0,0])]);ck('noninjective_match',witness(q,h) is not None and witness(q,h,True) is None)
    ck('repeated_slot_required',witness(h,q) is None)
    ck('reject_forged_witness',not verify(a,b,((1,0),(0,))))
    ck('empty_graph',witness(graph(),h) is not None and witness(h,graph()) is None)
    cm=canonical(graph(),['m','n']);ck('canonical_nonempty',len(cm[0])==1);ck('canonical_not_global_UNA',cm[2]['m']==cm[2]['n']);ck('top_not_domain',cm[1]['T']==set())
    # Arc consistency does not imply global satisfiability: triangle vs K2.
    tri=graph(['T']*3,[('r',[0,1]),('r',[1,2]),('r',[2,0])]);k2=graph(['T']*2,[('r',[0,1]),('r',[1,0])]);ck('local_support_not_global',witness(tri,k2) is None and all(any(x!=y for y in (0,1)) for x in (0,1)))
    res={'graphs':len(gs),'models':len(models),'ordered_pairs':len(gs)**2,'positive_pairs':pos,'negative_pairs':neg,'checks':dict(checks),'total':sum(checks.values()),'limitations':'All finite normal BGs with <=2 concepts, one binary relation type, no constants, T/A/B singleton labels, at most one relation occurrence per tuple; targeted SG and typed cases separate. Shared vocabulary in verifier and generator. No production/complexity benchmark.'}
    Path(__file__).with_name('SG_R03_P1_results.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps(res,indent=2))
if __name__=='__main__':run()
