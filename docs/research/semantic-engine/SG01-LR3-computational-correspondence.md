# SG01-LR3 — Third examination: operational contracts, countermodels and hardened reference

**Date:** 2026-12-10. **Disposition:** ACCEPTED_WITHIN_SCOPE — additional bounded synthetic reference only. Owner requested two additional passes and three or more passes as needed for each document. This is the third SG01 pass; both exact core PDFs were reopened and the formal requirements of LR2 were used. No new core literature, production code, solver/backend selection, official OI, migration or mathematical admission. GitHub read attempts returned internal errors; this supplement is local, not committed. Last verified baseline is `a1163d11170729f24a7fd2a0d7b8052add252480`. The actual current repository HEAD has not been independently re-established.

## 1. Source-based computational reading (LS2/4/5/8/9)

Both exact source fingerprints and page conventions are in [LR2](SG01-LR2-formal-semantic-foundations.md). Woods §III.6–10 pp.24–37 distinguishes attributes, constraints, descriptions, relation arity and assertions; §IV.1 pp.39–43 shows that an update may lose source-role information; §IV.5 pp.52–54 distinguishes slot signature and instantiated arguments; §IV.6 pp.55–68 argues for scope, dependence and possibly separate associative indexing. Sowa §§5.1–2 pp.214–222 supplies role-labelled incidence, binding, dialect, type and actor distinctions; §5.3 pp.224–226 supplies directional transformation rules; §5.4 pp.230–233 supplies assertion/context limits. Reopened actual pages, not only prior summaries. LR2 describes exact targeted reading and visual inspection. No new claim of a full source collation. No new ScholarGPT result or external source needed for the specified two uploaded texts.

| LS mode | Operational question and outcome |
|---|---|
| LS2 | Does the first-pass decoder reject data it cannot recover? Does a successful graph join establish a shared witness? Do actor I/O labels establish a function? Answer: no without the missing contracts; concrete discriminators below. |
| LS4 | Distinguish physical key, raw ID, occurrence, denotation, record equality, graph image, semantic equality, definedness, claim and authority. |
| LS5 | Source record → validate signature → encode profile → independently inspect image and reconstruct → compare admitted observations. Separate evaluator/solver and consumer authority. No automatic inference from storage. |
| LS8 | Replay 12 existing fixture families, enumerate finite function graphs, quantifier dependencies and common-witness cases. Challenge first-pass field selection and cross-sort raw IDs. Exact checks, not benchmark or proof of universal correctness. |
| LS9 | Fixed finite data grammar, no arbitrary graph input, no real source authority, no binders or type hierarchies in codec, model assumptions explicitly stipulated. Reject unsupported/invalid data rather than assign false. |

## 2. Audit of the first-pass reference

The earlier committed code appears in the conversation. Fresh connector retrieval failed; the following are scoped observations of that exact visible code, not a claim about the latest repository implementation.

1. A decoder reconstructed only selected fields from A edges, ignoring unknown keys. That was consistent with its stated narrow exact-image guarantee, but acceptance of a graph outside the exact image would not ensure recoverability. `F01` demonstrates identical selected fields from otherwise different edge objects. Unknown-field policy is necessary for strict transfer; an intentionally lossy projection may instead declare a limited observation. Do not claim every decoder must reject extensions; version-compatible preservation/opaque extension is a different profile.
2. The B encoder used separately tagged term/record vertices but raw IDs for edge endpoints. With term ID `f` and relation occurrence ID `f`, the implicit record-to-term convention can decode the generated graph in its own two-sort grammar; a generic carrier with globally unique vertex IDs cannot use the raw vertex IDs unchanged. The first pass did not establish this physical mapping. F04 uses globally disjoint prefixed keys `t:f`, `r:f`; both refer to their own sorts, not equality of denotations. No new repository class is needed to state this obligation.
3. First-pass validation constrained types on used argument slots, not the type vocabulary of isolated terms; it did not define every unknown-field or canonical-order policy. The strengthened codec checks the finite vocabulary and exact fields; it refuses rather than silently normalizes a wire image. No claim of robust arbitrary malformed JSON handling; input shapes/types are restricted and exceptions are not production receipts.
4. I/O roles can be recovered from a fixed known signature, so omission in a representation does not by itself prove irrecoverable information loss. If the signature/version is not preserved, recovery is not guaranteed. Strengthened F10 checks a function condition separately from role encoding. This corrects a potential overinterpretation of LR1's refusal discriminator.
5. The first-pass record vocabulary has arities ≥1 and opaque scope names. It cannot evaluate nullary propositions, quantified regions, relative-clause roles or function meaning. The proposed global signature is widened in LR2, not the current executable fragment. A version tag alone does not prove freshness, provenance or authority. The model examples are separate from the codec, not a claim of a semantic evaluator embedded in the carrier.

## 3. Reference profile and mathematical obligations

A record x contains a fixed term table (typed IDs), scope inventory and relation occurrences with ID, predicate, ordered args, scope and act. The finite predicate signatures are calls, between, divide and owns; no real software or scientific truth implied. For Profile A, two ordered argument occurrences and full fields are stored as an edge. For B, each relation record becomes one vertex, ordered role-labelled edges link to term vertices. Disjoint physical key injection k_T(t)='t:'+id(t), k_R(r)='r:'+id(r) preserves namespaces by prefix and valid raw-ID grammar. Duplicate endpoint pairs remain distinct occurrences; repeated argument targets retain distinct slots. Version `sg01-p3` denotes only the toy wire grammar.

Define E_p as encoder and D_p as decoder on the declared exact image. Required left-inverse D_p(E_p(x))=x follows structurally from complete unique keys, exact slots and fields. Exact-image reflection E_p(D_p(g))=g is explicitly checked after decoding; otherwise refused. This deliberately preserves collection order for the toy wire grammar, although logical conjunction or graph equality may ignore order. Equality uses Python list/dict structural equality over the restricted plain-data schema, not byte-level canonicalization. Proof sketch is conditional on validation and stipulated data, not independent reviewer approval or verification of all Python input cases. The encoder/decoder share validation; this reduces duplicated logic but is not an independent production verifier. An independently authored relational or graph interpretation, physical backend adapter and source correspondence are still needed. No general computability or actual package proof inferred.

On the common admitted binary fragment, translation T_AB=E_B∘D_A and reverse T_BA=E_A∘D_B are exact on the corresponding images; B outside A's binary domain is refused. Role labels are determined by the fixed signature in this toy, not arbitrary multilingual semantics. A specialized data structure remains possible when operation/expressivity requires it. No performance comparison or selection of a universal model.

## 4. Declared finite experiment and results

Preserve the twelve named F01–F12 fixture families from LR1; this is a stronger second replay on those concerns, not twelve additional new corpus members. The record payloads and controlled perturbations are extended as stated; do not count them as independent empirical samples. Each named group contains explicit checks. Fixed cap 8 terms, 4 records, 2 scopes, 12 nodes, 16 edges, four signatures, maximum arity four. F10 enumerates all 16 binary relations on D={0,1}, comparing row-fiber conditions against the four independently enumerated function graphs. F11 enumerates the same 16 relations and four function graphs, checking existence of witness expansion against quantifier evaluation. F12 enumerates the 16 pairs of unary extensions of D and four Boolean valuations. No unbounded search, no new external call in the replay, no actual graph libraries or production package. Python standard library only. Fixture conditions written before execution, same investigator; exhaustive only within those tiny domains.

| Fixture | Strengthened discriminator | Expected outcome matched |
|---|---|---|
| F01 | Exact A/B round trip, A→B translation, old selected-field collision, unknown-field refusal | Yes |
| F02 | Higher arity with repeated argument, three slots, A unsupported | Yes |
| F03 | Ordered argument swap versus unordered projection | Yes |
| F04 | Cross-sort same raw ID, distinct physical keys, duplicate record payloads | Yes |
| F05 | Same proposition content, different recorded assertion/quotation selection | Yes |
| F06 | Exact scope and old version refusal | Yes |
| F07 | Wrong argument type, unused term outside vocabulary | Yes |
| F08 | Different ID count from denotation count in two stipulated models | Yes |
| F09 | Duplicate slot, wrong target sort, malformed physical key | Yes |
| F10 | Actor roles preserved, independently enumerated function graphs | Yes |
| F11 | Dependent choice versus common witness; arbitrary expansion not equivalent | Yes |
| F12 | Common-witness join direction, same-witness copy, negation reversal, commutation | Yes |

Actual run: 12/12 groups and 38/38 named checks returned true. In addition the loops contain their stated per-relation assertions. Counts are not a measurement of model performance.

### F10 — functional relation

Of the 16 relations D×D, four are total and single-valued; five total but multivalued; five non-total single-valued; two non-total multivalued. Empty relation falls in non-total single-valued. Exact set equality with the four graphs of functions D→D is checked. A data structure that can store I/O role labels can store both functional and nonfunctional relations; a separate interpreted constraint or operation must distinguish them. No actual IntegerDivide execution or total division claim (zero divisor and domain policy remain SG06 obligations).

### F11 — scope and dependency

Nine of 16 relations satisfy ∀x∃y R(x,y); seven satisfy ∃y∀x R(x,y); two distinguish them. Eight of the nine satisfying A have at least one fresh-function interpretation failing ∀x R(x,f(x)); the complete relation is the only satisfying A in which every function graph is contained. The code checks existence of a suitable function expansion iff A, not arbitrary expansion truth. On the original source, this corresponds to Woods' dependency discussion, not an executed Skolemizer. General first-order satisfiability and validity are not tested.

### F12 — join, copy and polarity

Nine of 16 predicate-extension pairs satisfy separate existential witnesses; seven satisfy common-witness join; two have separate witnesses but no shared one. All 16 satisfy joined⇒independent, and the negated direction ¬independent⇒¬joined. Same-witness copy idempotence checked in all 16 pairs; conjunction commutation checked on four valuations. The selected finite model checks agree with the analytic argument in LR2, but are not a proof of general CG homomorphism completeness. A legitimate join may specialize rather than deduce; distinguish proposal from accepted fact. SG02 must formalize projection semantics and SG03/04 polarity/binding rules in their own declared fragments.

## 5. Replay source and actual output

The following code is the exact locally executed script. It is not production Python or an installed Graph Engine adapter. It can be replayed directly with Python 3 using the standard library. The input validation contract promises well-shaped bounded plain containers, not a hostile-input parser. The fixture exceptions are controlled refusal reasons, not signed/immutable verification receipts. F01's old decoder is only the selected-field extraction reproduced from LR1, not a whole-code rerun of the historical JavaScript. F04 tests physical key collision for the old raw-ID design, not a demonstrated production bug.

```python
"""SG01 P3: 12 reused named discriminators. Synthetic research, not repository code.
Predeclared bounds: 8 terms, 4 records, 2 scopes; 12 nodes, 16 edges.
F10/F11/F12 each examine 16 finite relations/valuations, no search beyond those.
"""
import copy, itertools, json, re
SIG={'calls':('Function','Function'),'between':('Number',)*3,'divide':('Number',)*4,'owns':('Person','Object')}
ROLE={'calls':('caller','callee'),'between':('left','middle','right'),'divide':('input1','input2','output1','output2'),'owns':('owner','object')}
T=[dict(id=i,type=t) for i,t in [('f','Function'),('g','Function'),('a','Number'),('b','Number'),('c','Number'),('d','Number'),('p','Person'),('q','Object')]]
class Refusal(ValueError): pass
def require(b,reason):
    if not b: raise Refusal(reason)
def fields(x,keys): require(type(x) is dict and set(x)==set(keys.split()),'FIELDS')
def ident(x): return type(x) is str and re.fullmatch('[A-Za-z][A-Za-z0-9_]{0,15}',x) is not None
def unique(xs): return len(set(xs))==len(xs)
def record(id,pred,args,scope='s1',act='asserted'):
    return dict(id=id,pred=pred,args=args,scope=scope,act=act)
def data(*rs): return dict(terms=copy.deepcopy(T),scopes=['s1','s2'],records=list(rs))
def validate(x):
    fields(x,'terms scopes records')
    require(all(type(x[k]) is list for k in x),'LIST')
    require(len(x['terms'])<=8 and len(x['records'])<=4 and len(x['scopes'])<=2,'LIMIT')
    for t in x['terms']:
        fields(t,'id type'); require(ident(t['id']) and t['type'] in {'Function','Number','Person','Object'},'TERM')
    require(all(ident(s) for s in x['scopes']),'SCOPE_ID')
    for r in x['records']:
        fields(r,'id pred args scope act');require(ident(r['id']),'RECORD_ID')
        require(type(r['pred']) is str and r['pred'] in SIG,'PRED')
        require(type(r['args']) is list and len(r['args'])==len(SIG[r['pred']]),'ARITY')
        require(r['scope'] in x['scopes'] and r['act'] in ('asserted','quoted'),'SCOPE_ACT')
        require(all(ident(a) for a in r['args']),'ARG_ID')
    require(unique([t['id'] for t in x['terms']]) and unique([r['id'] for r in x['records']]) and unique(x['scopes']),'DUP_ID')
    ty={t['id']:t['type'] for t in x['terms']}
    for r in x['records']: require(tuple(ty.get(a) for a in r['args'])==SIG[r['pred']],'SLOT_TYPE')
def encode(x,p):
    validate(x);require(p in ('A','B'),'PROFILE')
    require(p!='A' or all(len(r['args'])==2 for r in x['records']),'UNSUPPORTED')
    ns=[dict(key='t:'+t['id'],tag='term',**t) for t in x['terms']];es=[]
    for r in x['records']:
        md={k:r[k] for k in ('id','pred','scope','act')}
        if p=='A': es.append(dict(**md,src='t:'+r['args'][0],dst='t:'+r['args'][1]))
        else:
            ns.append(dict(key='r:'+r['id'],tag='record',**md))
            for i,a in enumerate(r['args']):es.append(dict(src='r:'+r['id'],dst='t:'+a,slot=i,role=ROLE[r['pred']][i]))
    return dict(version='sg01-p3',profile=p,scopes=list(x['scopes']),nodes=ns,edges=es)
def decode(g):
    fields(g,'version profile scopes nodes edges');require(g['version']=='sg01-p3','VERSION');p=g['profile'];require(p in ('A','B'),'PROFILE')
    require(all(type(g[k]) is list for k in ('nodes','edges','scopes')),'LIST');require(len(g['nodes'])<=12 and len(g['edges'])<=16,'LIMIT')
    ns=g['nodes'];es=g['edges'];ts=[];rs=[]
    for n in ns:
        require(type(n) is dict and n.get('tag') in ('term','record'),'TAG');tag=n['tag']
        fields(n,'key tag id type' if tag=='term' else 'key tag id pred scope act');require(ident(n['id']),'ID')
        require(n['key']==('t:' if tag=='term' else 'r:')+n['id'],'KEY')
        if tag=='term':ts.append(dict(id=n['id'],type=n['type']))
        else: require(p=='B','TAG');rs.append(n)
    require(unique([n['key'] for n in ns]),'DUP_KEY');keys={n['key']:n['tag'] for n in ns}
    out=[]
    for e in es:
        fields(e,'id pred scope act src dst' if p=='A' else 'src dst slot role')
        require(keys.get(e['src'])==('term' if p=='A' else 'record') and keys.get(e['dst'])=='term','ENDPOINT')
        if p=='A':out.append(record(e['id'],e['pred'],[e['src'][2:],e['dst'][2:]],e['scope'],e['act']))
        else:require(type(e['slot']) is int and 0<=e['slot']<4,'SLOT')
    if p=='B':
        for r in rs:
            require(r['pred'] in SIG,'PRED');re=sorted([e for e in es if e['src']==r['key']],key=lambda e:e['slot']);require(len(re)==len(SIG[r['pred']]),'ARITY')
            require(all(e['slot']==i and e['role']==ROLE[r['pred']][i] for i,e in enumerate(re)),'SLOT_ROLE')
            out.append(record(r['id'],r['pred'],[e['dst'][2:] for e in re],r['scope'],r['act']))
    x=dict(terms=ts,scopes=list(g['scopes']),records=out);validate(x)
    # Strict image contract: no unannounced field loss or ordering normalization.
    require(encode(x,p)==g,'NOT_EXACT_IMAGE');return x
# Only well-shaped plain JSON containers with bounded fields are promised; not a hostile-input service.
def refuses(fn,reason):
    try:fn()
    except Refusal as e:return str(e)==reason
    return False
def rt(x,p):return decode(encode(x,p))==x
def claim(x,s):return [r['id'] for r in x['records'] if r['scope']==s and r['act']=='asserted']
def project(x):return [(r['pred'],tuple(r['args'])) for r in x['records']]
# Minimal faithful extraction of the previous A decoder's selected field behavior.
def p1_selected_edge(e):return {k:e[k] for k in ('id','pred','scope','act','from','to')}
D=(0,1); pairs=list(itertools.product(D,repeat=2)); relations=[set(p for p,bit in zip(pairs,bits) if bit) for bits in itertools.product((0,1),repeat=4)]
results=[]
def test(id,checks,detail):
    assert all(checks.values()), (id,checks)
    results.append(dict(id=id,checks=checks,detail=detail))
x=data(record('r','calls',['f','g']));g=encode(x,'A');g2=copy.deepcopy(g);g2['edges'][0]['unexpected']='lost'
old={'id':'r','pred':'calls','scope':'s1','act':'asserted','from':'f','to':'g'}
test('F01',{'A':rt(x,'A'),'B':rt(x,'B'),'translate_AB':encode(decode(g),'B')==encode(x,'B'),'old_selected_fields_collision':p1_selected_edge(old)==p1_selected_edge(dict(old,unexpected='lost')),'reject_extra':refuses(lambda:decode(g2),'FIELDS')},'Exact image is a narrower contract than permissive record extraction.')
tern=data(record('r','between',['a','b','a']))
test('F02',{'B':rt(tern,'B'),'A_refuses':refuses(lambda:encode(tern,'A'),'UNSUPPORTED'),'repeat_role_count':len(encode(tern,'B')['edges'])==3},'Repeated argument occurrences remain distinct even when endpoints coincide.')
y=data(record('r','calls',['g','f']))
test('F03',{'ordered_difference':encode(x,'B')!=encode(y,'B'),'unordered_collision':sorted(x['records'][0]['args'])==sorted(y['records'][0]['args']),'B':rt(y,'B')},'Argument-role preservation is not symmetry of the predicate.')
dup=data(record('f','calls',['f','g']),record('r2','calls',['f','g']));gb=encode(dup,'B')
test('F04',{'A':rt(dup,'A'),'B':rt(dup,'B'),'tagged_keys':unique([n['key'] for n in gb['nodes']]),'raw_id_collision':not unique([n['id'] for n in gb['nodes']]),'one_tuple':len(set(project(dup)))==1},'A term and relation can share raw spelling; physical keys must retain sort. Duplicate content is not duplicate occurrence.')
q=data(record('r','calls',['f','g'],act='quoted'))
test('F05',{'projection_collision':project(q)==project(x),'asserted_vs_quoted':claim(x,'s1')!=claim(q,'s1'),'exact':rt(q,'B')},'Assertion selector is not a truth evaluator. Definitional/relative-clause roles remain outside this codec.')
s=data(record('r','calls',['f','g'],scope='s2'));stale=encode(s,'B');stale['version']='v0'
test('F06',{'exact_scope':claim(s,'s1')==[] and claim(s,'s2')==['r'],'version_refusal':refuses(lambda:decode(stale),'VERSION'),'roundtrip':rt(s,'B')},'Version tag is syntax only, not proof of freshness or receipt authenticity.')
bad=data(record('r','owns',['q','p']));bad2=data();bad2['terms'][0]['type']='Unknown'
test('F07',{'wrong_slot':refuses(lambda:encode(bad,'B'),'SLOT_TYPE'),'unused_invalid_type':refuses(lambda:encode(bad2,'B'),'TERM')},'Strict type policy rejects; no classical truth value assigned.')
m1={'f':0,'g':0};m2={'f':0,'g':1}
test('F08',{'same_key_not_required':len(set(m1.values()))==1,'different_denotation_possible':len(set(m2.values()))==2,'exact':rt(x,'A')},'No unique-name axiom in the selected interpretive countermodels.')
a=encode(x,'B');a['edges'][1]['slot']=0;b=encode(x,'B');b['edges'][1]['dst']='r:r';c=encode(x,'B');c['nodes'][0]['key']='t:bad'
test('F09',{'duplicate_slot':refuses(lambda:decode(a),'SLOT_ROLE'),'wrong_endpoint_sort':refuses(lambda:decode(b),'ENDPOINT'),'wrong_key':refuses(lambda:decode(c),'KEY')},'Adverse graph mutations explicitly refused.')
# F10 finite binary analog of actor input/output split. Independent enumeration of functions.
fun_graphs=[{(a,b) for a,b in zip(D,ys)} for ys in itertools.product(D,repeat=2)]
counts={'total_single':0,'total_multi':0,'partial_single':0,'partial_multi':0}
for rel in relations:
    fibers=[{b for a,b in rel if a==i} for i in D];total=all(fibers);single=all(len(f)<=1 for f in fibers)
    key=('total' if total else 'partial')+'_'+('single' if single else 'multi');counts[key]+=1
    assert (total and single)==(rel in fun_graphs)
actor=data(record('r','divide',['a','b','c','d']))
test('F10',{'actor_role_codec':rt(actor,'B'),'four_total_functions':counts['total_single']==4,'all_relations_classified':sum(counts.values())==16,'nonfunctions_exist':counts['total_multi']+counts['partial_multi']+counts['partial_single']==12},counts)
# F11 all 16 binary relations on D; expansion with a fresh unary function vs fixed shared witness.
qcounts={'forall_exists':0,'exists_forall':0,'strict_gap':0}; fixed_function_counterexamples=0
for rel in relations:
    ae=all(any((a,b) in rel for b in D) for a in D);ea=any(all((a,b) in rel for a in D) for b in D)
    exists_exp=any(fg<=rel for fg in fun_graphs);assert ae==exists_exp and (not ea or ae)
    qcounts['forall_exists']+=ae;qcounts['exists_forall']+=ea;qcounts['strict_gap']+=ae and not ea
    fixed_function_counterexamples+=ae and any(not fg<=rel for fg in fun_graphs)
test('F11',{'dependent_choice':qcounts=={'forall_exists':9,'exists_forall':7,'strict_gap':2},'not_all_expansions':fixed_function_counterexamples>0},dict(**qcounts,fixed_function_counterexamples=fixed_function_counterexamples))
# F12 shared witness vs independent witnesses, 16 pairs of unary predicate extensions.
sets=[{a for a,bit in zip(D,bits) if bit} for bits in itertools.product((0,1),repeat=2)];jc={'independent':0,'joined':0,'strict_gap':0,'copy_same_witness':0,'negation_reverses':0}
for P,Q in itertools.product(sets,repeat=2):
    u=bool(P) and bool(Q);v=bool(P&Q);assert not v or u
    jc['independent']+=u;jc['joined']+=v;jc['strict_gap']+=u and not v;jc['copy_same_witness']+=all((a in P)==((a in P) and (a in P)) for a in D);jc['negation_reverses']+=not (not u) or not v
W=list(itertools.product((False,True),repeat=2));va=[p and q for p,q in W];vb=[q and p for p,q in W]
test('F12',{'join_direction':jc=={'independent':9,'joined':7,'strict_gap':2,'copy_same_witness':16,'negation_reverses':16},'commutation':va==vb},jc)
assert len(results)==12
print(json.dumps({'fixtures':len(results),'checks':sum(len(x['checks']) for x in results),'results':results},indent=2,ensure_ascii=False))
```

Actual output:

```json
{
  "fixtures": 12,
  "checks": 38,
  "results": [
    {
      "id": "F01",
      "checks": {
        "A": true,
        "B": true,
        "translate_AB": true,
        "old_selected_fields_collision": true,
        "reject_extra": true
      },
      "detail": "Exact image is a narrower contract than permissive record extraction."
    },
    {
      "id": "F02",
      "checks": {
        "B": true,
        "A_refuses": true,
        "repeat_role_count": true
      },
      "detail": "Repeated argument occurrences remain distinct even when endpoints coincide."
    },
    {
      "id": "F03",
      "checks": {
        "ordered_difference": true,
        "unordered_collision": true,
        "B": true
      },
      "detail": "Argument-role preservation is not symmetry of the predicate."
    },
    {
      "id": "F04",
      "checks": {
        "A": true,
        "B": true,
        "tagged_keys": true,
        "raw_id_collision": true,
        "one_tuple": true
      },
      "detail": "A term and relation can share raw spelling; physical keys must retain sort. Duplicate content is not duplicate occurrence."
    },
    {
      "id": "F05",
      "checks": {
        "projection_collision": true,
        "asserted_vs_quoted": true,
        "exact": true
      },
      "detail": "Assertion selector is not a truth evaluator. Definitional/relative-clause roles remain outside this codec."
    },
    {
      "id": "F06",
      "checks": {
        "exact_scope": true,
        "version_refusal": true,
        "roundtrip": true
      },
      "detail": "Version tag is syntax only, not proof of freshness or receipt authenticity."
    },
    {
      "id": "F07",
      "checks": {
        "wrong_slot": true,
        "unused_invalid_type": true
      },
      "detail": "Strict type policy rejects; no classical truth value assigned."
    },
    {
      "id": "F08",
      "checks": {
        "same_key_not_required": true,
        "different_denotation_possible": true,
        "exact": true
      },
      "detail": "No unique-name axiom in the selected interpretive countermodels."
    },
    {
      "id": "F09",
      "checks": {
        "duplicate_slot": true,
        "wrong_endpoint_sort": true,
        "wrong_key": true
      },
      "detail": "Adverse graph mutations explicitly refused."
    },
    {
      "id": "F10",
      "checks": {
        "actor_role_codec": true,
        "four_total_functions": true,
        "all_relations_classified": true,
        "nonfunctions_exist": true
      },
      "detail": {
        "total_single": 4,
        "total_multi": 5,
        "partial_single": 5,
        "partial_multi": 2
      }
    },
    {
      "id": "F11",
      "checks": {
        "dependent_choice": true,
        "not_all_expansions": true
      },
      "detail": {
        "forall_exists": 9,
        "exists_forall": 7,
        "strict_gap": 2,
        "fixed_function_counterexamples": 8
      }
    },
    {
      "id": "F12",
      "checks": {
        "join_direction": true,
        "commutation": true
      },
      "detail": {
        "independent": 9,
        "joined": 7,
        "strict_gap": 2,
        "copy_same_witness": 16,
        "negation_reverses": 16
      }
    }
  ]
}
```

## 6. Reconciliation and residuals

| Obligation | Pass 3 disposition | Next route |
|---|---|---|
| Record/physical key preservation | Restricted codec strengthened; no native carrier test | SG02 and SG08; MF-A-0015/0016/0062, MRB-010 |
| Field/schema/version exactness | Exact image checked on toy profile; no actual version migration | SG08, MRB-010 |
| Nullary predicates and nested regions | Not encoded | SG03/04; no new core |
| Context/identity and relative clause roles | Distinctions specified, not implemented | SG04 / CRB-001/002 as scoped |
| Function graph totality/single-valuedness | Finite discriminators checked, analytic formalization pending | SG06 |
| Common witness and polarity | Finite and analytic discriminator, no complete graph calculus | SG02/03/04 |
| Skolem dependency | Finite expansion witness only, no generic Skolemizer | SG04; unrestricted MRB-001/005 |
| Source evidence and authority | No actual evidence/receipt/consumer tested | R5 MF-A-0014/0038 and MRB-010 |
| General canonicalization | MF-A-0111 remains pending | SG08 if concrete need, MRB-010 otherwise |

No new numeric MF IDs locally. LR2 P2-C1–C3 are paper-local candidate refinements for reconciliation with current active register; these are not novel theorem claims and may be subsumed by existing records. Keep all historical and active records. No essential obligation waived. SG01 third pass is complete within this narrowed scope; richer logic and graph implementation are not ready for admission. No recommendation for a fourth SG01 pass merely to increase count: remaining questions are deliberately routed to SG02–08. If a later selected operation depends on an unresolved SG01 requirement, reopen a targeted source section and its dependency, not the entire literature programme.

## 7. Proposed roadmap amendment — owner-directed, pending repository write

The owner explicitly requested two additional passes for SG01 and three or more as needed per document. This supersedes the former two-round ceiling for source examination. Adopt three targeted critical passes per core document as a working baseline: (1) conceptual/source reconstruction and LS2/4/5/8/9; (2) formal definitions, proof and assumption challenge; (3) operational/algorithmic correspondence, counterexamples, source fidelity and implementation risks. Reuse earlier readings where source appears in multiple units; never assume a source has been exhausted just because its unit passed. Additional passes when a specific material uncertainty, missing proof, source ambiguity, failed adverse check or new necessary operation justifies them. Before any additional pass, record exact question, source sections, finite evidence and replay limits, and exit condition. Preserve the eight units and nine core lineages, original 12 named fixture families per unit / 96 ceiling unless the owner authorizes a separate scope change; multiple checks/finite perturbations within a family are explicitly counted and capped. No mandatory quota of new MF records. Stop on scope-specific adequacy, explicit narrowing or logged blocker; do not silently waive necessary proof or keep reviewing indefinitely. Distinguish source-reading passes from independent reviewer qualification, production test cycles and implementation authorization.

Repository integration plan after connectivity returns: verify current main and prior SG01 record, reconcile deltas against live MF register and backlog, commit LR2/LR3 and the dated roadmap amendment, append source-intake and README status and scoped MRB/CRB/MF cross-references, preserve the original SG01 report and all prior entries, no duplicate IDs. Approach B, QF, S00 remain held. No commit attempted while read access is failing; no branch update claimed. User requested rigorous multi-pass review, not production migration.