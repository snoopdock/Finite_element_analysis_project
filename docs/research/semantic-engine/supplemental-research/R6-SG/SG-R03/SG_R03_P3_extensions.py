"""SG-R03 P3 bounded discriminators, not an implementation of the entire book.
Run: python SG_R03_P3_extensions.py. Only Python standard library.
Flat relational atoms, finite explicit domains, no equality or type hierarchy
except the separate polarity-order fixtures. Named-domain test is bounded.
"""
from itertools import product, combinations
from collections import Counter
from pathlib import Path
import json

counts=Counter()
def check(name, condition):
    if not condition: raise AssertionError(name)
    counts[name]+=1

def subsets(seq):
    seq=tuple(seq)
    for mask in range(1<<len(seq)):
        yield frozenset(a for i,a in enumerate(seq) if (mask>>i)&1)

def vars_of(pattern):
    return sorted({x for atom in pattern for x in atom[1:] if x.startswith('?')})
def subst(pattern,m):
    return frozenset(tuple([a[0]]+[m.get(x,x) for x in a[1:]]) for a in pattern)
def matches(pattern, facts, domain, fixed=None):
    fixed={} if fixed is None else dict(fixed)
    vs=[v for v in vars_of(pattern) if v not in fixed]
    for xs in product(domain,repeat=len(vs)):
        m={**fixed,**dict(zip(vs,xs))}
        if subst(pattern,m)<=facts:yield m

def materialize(facts,domain,rules,max_rounds):
    """Range-restricted positive rules; synchronous set saturation; replay log."""
    f=frozenset(facts); trace=[]
    for _ in range(max_rounds+1):
        additions=[]
        for j,(body,head) in enumerate(rules):
            if not set(vars_of(head))<=set(vars_of(body)):raise ValueError('non range restricted')
            for m in matches(body,f,domain):
                delta=subst(head,m)-f
                if delta:additions.append((j,m,delta))
        if not additions:return 'SATURATED',f,trace
        if len(trace)>=max_rounds:return 'UNKNOWN_BUDGET',f,trace
        new=f.union(*(d for _,_,d in additions))
        trace.append((f,additions,new));f=new
    raise AssertionError('unreachable')

def replay(initial,trace,rules,domain):
    """Checks exact delta, enabled body and grounded head. Does not check saturation."""
    f=frozenset(initial)
    for before,steps,after in trace:
        if before!=f or not steps:return False
        union=set(f)
        for j,m,delta in steps:
            if not 0<=j<len(rules):return False
            b,h=rules[j]
            if set(m)!=set(vars_of(b)) or not set(m.values())<=set(domain):return False
            def ground(p):return { (row[0],*(m[x] if x.startswith('?') else x for x in row[1:])) for row in p }
            if not ground(b)<=f or not delta or set(delta)!=ground(h)-f:return False
            union.update(delta)
        if frozenset(union)!=after:return False
        f=after
    return True

def pos_violations(facts,domain,body,whole):
    return [m for m in matches(body,facts,domain) if not any(True for _ in matches(whole,facts,domain,m))]

def pg_complete(pos,neg,universe):
    for extra in subsets(set(universe)-pos-neg):
        yield pos|extra, neg|(set(universe)-pos-neg-extra)

def signed_facts(p,n):
    return frozenset( ('+'+a[0],*a[1:]) for a in p)|frozenset( ('-'+a[0],*a[1:]) for a in n)

def pg_entails(q,pos,neg,universe,domain):
    if pos&neg: return 'INCONSISTENT',None
    for p,n in pg_complete(pos,neg,universe):
        if not any(True for _ in matches(q,signed_facts(p,n),domain)):return 'NO',(p,n)
    return 'YES',None

def run():
    domain=('a','b','c')
    edges=tuple(('r',a,b) for a,b in product(domain,repeat=2))
    trans=((('r','?x','?y'),('r','?y','?z')),(('r','?x','?z'),))
    closure_cases=0; round_hist=Counter()
    for f in subsets(edges):
        st,c,t=materialize(f,domain,[trans],9)
        # Independent Warshall oracle, including nonempty walks returning to origin.
        reach={(a,b) for _,a,b in f}
        for k in domain:
            for i in domain:
                for j in domain:
                    if (i,k) in reach and (k,j) in reach:reach.add((i,j))
        check('range_restricted_closure',st=='SATURATED' and c==frozenset(('r',a,b) for a,b in reach))
        check('rule_trace_replay',replay(f,t,[trans],domain))
        check('closure_idempotence',materialize(c,domain,[trans],0)[:2]==('SATURATED',c))
        round_hist[len(t)]+=1;closure_cases+=1
    f={('r','a','b'),('r','b','c')};st,c,t=materialize(f,domain,[trans],0)
    check('budget_unknown',st=='UNKNOWN_BUDGET' and ('r','a','c') not in c)
    st,c,t=materialize(f,domain,[trans],9);before,steps,after=t[0]
    check('forged_rule_delta',not replay(f,[(before,steps,after|{('r','c','a')})],[trans],domain))
    # Positive universal/existential obligations vs negative forbidden patterns.
    body=(('A','?x'),);whole=body+(('r','?x','?y'),('B','?y'))
    f2=tuple(('A',a) for a in ('a','b'))+tuple(('B',a) for a in ('a','b'))+tuple(('r',a,b) for a,b in product(('a','b'),repeat=2))
    constraint_cases=0;pos_ok=neg_ok=0
    for f in subsets(f2):
        d=('a','b');viol=pos_violations(f,d,body,whole)
        expected={a for a in d if ('A',a) in f and not any(('r',a,b) in f and ('B',b) in f for b in d)}
        check('positive_constraint_quantifier',{m['?x'] for m in viol}==expected)
        forbidden=not any(True for _ in matches(whole,f,d))
        expected_neg=not any(('A',a) in f and ('r',a,b) in f and ('B',b) in f for a,b in product(d,repeat=2))
        check('negative_constraint_quantifier',forbidden==expected_neg)
        pos_ok+=not viol;neg_ok+=forbidden;constraint_cases+=1
    # Generic redundant trigger: folding c -> a gives hom-equivalence, but raw test differs.
    core=frozenset({('A','a'),('B','b'),('r','a','b')});raw=core|{('A','c')}
    fold={'a':'a','b':'b','c':'a'}
    check('core_retraction_witness', all((a[0],*(fold[x] for x in a[1:])) in core for a in raw) and core<=raw and all(fold[x]==x for x in ('a','b')))
    check('core_constraint_discriminator',not pos_violations(core,('a','b'),body,whole) and pos_violations(raw,domain,body,whole)==[{'?x':'c'}])
    # Rule vs constraint: same antecedent and obligation, different authority.
    base=frozenset({('A','a'),('B','b')});rr=(body,(('r','?x','b'),))
    st,closed,trace=materialize(base,('a','b'),[rr],4)
    check('constraint_does_not_assert',bool(pos_violations(base,('a','b'),body,whole)) and ('r','a','b') not in base)
    check('inference_repairs_obligation',st=='SATURATED' and not pos_violations(closed,('a','b'),body,whole) and replay(base,trace,[rr],('a','b')))
    check('negative_violation_persists',any(True for _ in matches(whole,closed,('a','b'))) and any(True for _ in matches(whole,closed|{('A','b')},('a','b'))))
    # Evolution: intermediate state must be admitted; terminal validity alone insufficient.
    start=frozenset({('B','b')});middle=start|{('A','a')};end=middle|{('r','a','b')}
    check('evolution_intermediate_guard',not pos_violations(start,('a','b'),body,whole) and bool(pos_violations(middle,('a','b'),body,whole)) and not pos_violations(end,('a','b'),body,whole))
    # Positive rule generating fresh witnesses: each last node remains active in a chain.
    chain={('A','n0')};lengths=[]
    for k in range(1,17):
        prev,new=f'n{k-1}',f'n{k}'
        check('existential_trigger_active',('A',prev) in chain and not any(a[0]=='s' and a[1]==prev for a in chain))
        chain|={('A',new),('s',prev,new)}
        check('fresh_witness',new!=prev and len({a[1] for a in chain if a[0]=='A'})==k+1)
        lengths.append({'steps':k,'concepts':k+1,'atoms':len(chain)})
    # Same predicate symbol in two different description boxes cannot be pooled.
    nested=frozenset({('descr','root','d','box'),('type','d','root'),('p','x','box'),('q','x','root')})
    scoped=(('p','?x','root'),('q','?x','root'))
    flat=frozenset((a[0],a[1]) for a in nested if a[0] in ('p','q'))
    check('context_leak',not any(True for _ in matches(scoped,nested,('d','x'))) and any(True for _ in matches((('p','?x'),('q','?x')),flat,('d','x'))))
    check('cross_box_shared_identity',any(True for _ in matches((('p','?x','box'),('q','?x','root')),nested,('d','x'))))
    # Root/owner binding of description edge, not just box labels.
    check('owner_binding',not any(True for _ in matches((('descr','root','x','box'),('p','?z','box')),nested,('d','x'))))
    # Exhaustive PG completion over two distinguished elements, flat unary p and binary r.
    # Positive r atoms fixed as facts, unmentioned r atoms not needed in queries (positive only).
    d=('a','b');us=tuple(('p',x) for x in d);re=tuple(('r',a,b) for a,b in product(d,repeat=2))
    qs=[(('+p','?x'),),(('-p','?x'),),(('+p','a'),),(('-p','b'),),(('+r','?x','?y'),('+p','?x'),('-p','?y')),(('+r','?x','?x'),), (('+p','?x'),('-p','?x'))]
    pg_cases=pg_yes=pg_no=0
    for es in subsets(re):
        for sts in product((-1,0,1),repeat=2):
            p=es|frozenset(a for a,s in zip(us,sts) if s==1);n=frozenset(a for a,s in zip(us,sts) if s==-1)
            # Enumerate all unary valuations independently, with direct formula evaluation.
            vals=[dict(zip(d,bits)) for bits in product((False,True),repeat=2) if all(bits[i]==(s==1) for i,s in enumerate(sts) if s)]
            for i,q in enumerate(qs):
                def evalq(v):
                    if i==0:return any(v.values())
                    if i==1:return not all(v.values())
                    if i==2:return v['a']
                    if i==3:return not v['b']
                    if i==4:return any(v[a] and not v[b] for _,a,b in es)
                    if i==5:return any(a==b for _,a,b in es)
                    return False
                status,cm=pg_entails(q,p,n,set(us)|set(es),d)
                truth=all(evalq(v) for v in vals)
                check('pg_completion_vs_valuation', (status=='YES')==truth)
                if status=='NO':
                    pp,nn=cm;v={a:('p',a) in pp for a in d}
                    check('pg_countercompletion',p<=pp and n<=nn and not pp&nn and not evalq(v));pg_no+=1
                else:pg_yes+=1
                pg_cases+=1
    # Classical excluded middle, one query, different witnesses in each completion.
    d=domain;es=frozenset({('r','a','b'),('r','b','c')});p=es|{('p','a')};n=frozenset({('p','c')});u=set(es)|{('p',x) for x in d}
    q=qs[4];check('classical_vs_direct',pg_entails(q,p,n,u,d)[0]=='YES' and not any(True for _ in matches(q,signed_facts(p,n),d)))
    check('explicit_conflict',pg_entails(q,p|{('p','c')},n,u,d)[0]=='INCONSISTENT')
    check('unknown_not_negative',not any(True for _ in matches((('-p','b'),),signed_facts(p,n),d)) and not any(True for _ in matches((('+p','b'),),signed_facts(p,n),d)))
    # Negation reverses subtype order: child <= person. +child and -person conflict.
    up={'child':{'child','person'},'person':{'person'}}
    check('polarity_order','person' in up['child'] and 'child' not in up['person'])
    # Module inclusion and exact-vs-transformed annotation retrieval.
    mods={'general':{'P','Q','R'},'specific':{'P','Q'}}
    check('module_monotonicity',mods['specific']<=mods['general']);check('module_violation',not {'R'}<=mods['specific'])
    ann=frozenset({('p','a')});target=(('q','a'),);modified=ann|{('q','a')}
    check('approximation_not_entailment',not any(True for _ in matches(target,ann,('a',))) and any(True for _ in matches(target,modified,('a',))))
    # Difference of answer sets is not proof of explicit negative literal.
    check('retrieval_difference_not_negation', not any(True for _ in matches(target,ann,('a',))) and not any(True for _ in matches((('-q','a'),),ann,('a',))))
    result={'assertions':dict(counts),'total':sum(counts.values()),'closure_cases':closure_cases,'closure_round_histogram':dict(round_hist),'constraint_cases':constraint_cases,'positive_constraint_satisfied':pos_ok,'negative_constraint_satisfied':neg_ok,'pg_query_cases':pg_cases,'pg_yes':pg_yes,'pg_no':pg_no,'existential_chain':lengths,'limitations':'Finite flat relational examples; fixed named domains; PG test completes unary p only, r positive-only queries with minimal r extension; no full NTG compiler, core finder, unrestricted chase, FRC decision procedure, general PG arity/type hierarchy or production integration. Countercompletion is bounded profile evidence, not an independent arbitrary-FOL solver.'}
    Path(__file__).with_name('SG_R03_P3_results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':run()
