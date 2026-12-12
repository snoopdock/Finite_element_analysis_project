"""Bounded P2 supplement; requires exact archived P1 module in same directory."""
import json
from copy import deepcopy
from itertools import product
import SG_R09_P1_attributed as p1

PROFILE = 'SG-R09-P2-v1'
RULES = ('inc', 'double')
COUNTS = dict(S04=0, S05=0, S06=0)
STATS = dict(guard_pairs=0, both_orders=0, unequal_orders=0, blocked_orders=0,
             nac_cases=0, nac_refused=0, produce_forbid=0, censuses=0,
             mixed=0, empty=0, unknown=0, joint_unsafe=0, mutations=0)

def check(k, ok):
    if not ok: raise AssertionError((k, COUNTS[k]))
    COUNTS[k] += 1

def graph(x, y=None, mask=0):
    es = [['a','u','v','A',x]]
    if y is not None: es.append(['b','v','w','A',y])
    for i, u in enumerate(('u','u','v','w')):
        if mask & (1 << i): es.append(['k'+str(i),u,u,'B',0])
    return dict(V=['u','v','w'], E=es)

def req(g, r, e):
    return dict(profile=PROFILE, graph=deepcopy(g), rule=r, match=e)

def valid(q):
    return (type(q) is dict and set(q)=={'profile','graph','rule','match'}
            and q['profile']==PROFILE and q['rule'] in RULES
            and type(q['match']) is str and p1.valid_graph(q['graph']))

def result(status, reason, post=None, blockers=None):
    return dict(status=status, reason=reason, post=post, blockers=blockers or [])

def apply(q):
    if not valid(q): return result('INVALID','request')
    g=q['graph']; d={e[0]:e for e in g['E']}; e=d.get(q['match'])
    if e is None or e[3]!='A' or e[1]==e[2]: return result('REFUSED','match')
    x=e[4]
    if q['rule']=='inc':
        bad=sorted(z[0] for z in g['E'] if z[3]=='B' and z[1]==e[1] and z[2]==e[1])
        if bad: return result('REFUSED','NAC',blockers=bad)
        z=x+1
    else:
        if x>2: return result('REFUSED','guard')
        z=2*x
    if z>16: return result('UNKNOWN','value_cap')
    h=deepcopy(g)
    next(a for a in h['E'] if a[0]==e[0])[4]=z
    return result('ADMITTED','ok',h)

def oracle(q):
    if not valid(q): return result('INVALID','request')
    g=q['graph']; rows=g['E']; r=q['rule']; m=q['match']
    # Enumerate injective node assignments and edge images of the one-edge L.
    matches=[(u,v,e) for u,v in product(g['V'],repeat=2) if u!=v
             for e in rows if e[:4]==[m,u,v,'A']]
    if not matches: return result('REFUSED','match')
    u,v,e=matches[0]; x=e[4]
    if r=='inc':
        # NAC extends the fixed L by a distinct B loop at its source.
        ext=sorted(b[0] for a,b in product(rows,repeat=2)
                   if a==e and b[0]!=m and b[1:4]==[u,u,'B'])
        if ext: return result('REFUSED','NAC',blockers=ext)
        out=1+x
    else:
        if x not in (0,1,2): return result('REFUSED','guard')
        out=x+x
    if out not in range(17): return result('UNKNOWN','value_cap')
    return result('ADMITTED','ok',dict(V=g['V'][:],E=[a[:4]+[out if a[0]==m else a[4]] for a in rows]))

def canonical(x): return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)

def issue(q): return dict(request=deepcopy(q),result=apply(q))

def verify(q, receipt):
    if not valid(q) or type(receipt) is not dict or set(receipt)!={'request','result'}: return False
    try: return valid(receipt['request']) and canonical(receipt['request'])==canonical(q) and canonical(receipt['result'])==canonical(oracle(q))
    except (ValueError,TypeError): return False

def step(k,g,r,e):
    q=req(g,r,e); p=issue(q); check(k,verify(q,p)); check(k,g==q['graph'])
    return p['result']

def safe(g): return sum(e[4] for e in g['E'] if e[3]=='A')<=3

def inventory(g): return [(r,e[0]) for r in RULES for e in g['E'] if e[3]=='A' and e[1]!=e[2]]

def census(g, keys):
    exact=inventory(g); complete=len(keys)==len(exact) and set(keys)==set(exact)
    if len(set(keys))!=len(keys) or any(k not in exact for k in keys): return None
    outcomes=[apply(req(g,*k)) for k in keys]
    yes=sum(o['status']=='ADMITTED' and safe(o['post']) for o in outcomes)
    bad=sum(o['status']=='ADMITTED' and not safe(o['post']) for o in outcomes)
    unknown=not complete or any(o['status']=='UNKNOWN' for o in outcomes)
    # Three-valued decision: verified witness/refutation survives incompleteness.
    exists='YES' if yes else 'UNKNOWN' if unknown else 'NO'
    wlp='NO' if bad else 'UNKNOWN' if unknown else 'YES'
    wp='NO' if bad else 'UNKNOWN' if unknown else 'YES' if yes else 'NO'
    return dict(exists=exists,wlp=wlp,wp=wp,complete=not unknown,yes=yes,bad=bad)

def main():
    for x in range(5):
        g=graph(x); a=step('S04',g,'inc','a'); b=step('S04',g,'double','a')
        check('S04',a['status']=='ADMITTED' and b['status']==('ADMITTED' if x<=2 else 'REFUSED'))
        if b['status']!='ADMITTED': continue
        STATS['guard_pairs']+=1
        ab=step('S04',a['post'],'double','a'); ba=step('S04',b['post'],'inc','a')
        check('S04',ba['post']['E'][0][4]==2*x+1)
        if x<2:
            STATS['both_orders']+=1; STATS['unequal_orders']+=1
            check('S04',ab['post']['E'][0][4]==2*x+2 and ab['post']!=ba['post'])
        else:
            STATS['blocked_orders']+=1; check('S04',ab['reason']=='guard')
    for x,mask in product(range(5),range(16)):
        g=graph(x,1,mask); o=step('S05',g,'inc','a'); t=step('S05',g,'inc','b')
        check('S05',o['status']==('REFUSED' if mask&3 else 'ADMITTED'))
        check('S05',t['status']==('REFUSED' if mask&4 else 'ADMITTED'))
        check('S05',o['blockers']==['k'+str(i) for i in range(2) if mask&(1<<i)])
        STATS['nac_cases']+=2; STATS['nac_refused']+=(o['status']=='REFUSED')+(t['status']=='REFUSED')
    # Reuse actual P1 shift. It creates a B loop at v and disables inc(b).
    for x,y,z in product(range(5),repeat=3):
        if x<=y: continue
        g=graph(x,z); g['E'].append(['oldB','u','u','B',y])
        q=p1.request('shift',g,['a','oldB']); s=p1.issue(q)
        check('S05',s is not None and p1.verify(q,s))
        b=step('S05',g,'inc','b'); ab=step('S05',s['post'],'inc','b')
        sb=p1.request('shift',b['post'],['a','oldB']); sbp=p1.issue(sb)
        check('S05',b['status']=='ADMITTED' and ab['reason']=='NAC' and ab['blockers']==['newB'])
        check('S05',sbp is not None and p1.verify(sb,sbp)); STATS['produce_forbid']+=1
    for x,y,mask in product(range(5),range(5),range(16)):
        g=graph(x,y,mask); keys=inventory(g); c=census(g,keys)
        # Independent arithmetic census: each admitted increment adds 1 to total;
        # each admitted double adds that edge's current value. No shared producer.
        totals=([x+y+1] if not mask&3 else [])+([x+y+1] if not mask&4 else [])
        totals+=([2*x+y] if x<=2 else [])+([x+2*y] if y<=2 else [])
        good=sum(v<=3 for v in totals); bad=len(totals)-good
        check('S06',c==dict(exists='YES' if good else 'NO',wlp='NO' if bad else 'YES',wp='YES' if good and not bad else 'NO',complete=True,yes=good,bad=bad))
        STATS['censuses']+=1; STATS['mixed']+=bool(good and bad); STATS['empty']+=not totals
        check('S06',census(g,keys+keys[:1]) is None)
        partial=census(g,keys[:1]); check('S06',not partial['complete'] and partial['wlp'] in ('NO','UNKNOWN') and partial['wp'] in ('NO','UNKNOWN'))
        if x<=2 and y<=2:
            a=step('S06',g,'double','a'); b=step('S06',g,'double','b')
            ab=step('S06',a['post'],'double','b'); ba=step('S06',b['post'],'double','a')
            check('S06',ab['post']==ba['post'] and safe(ab['post'])==(2*x+2*y<=3))
            if safe(g) and safe(a['post']) and safe(b['post']) and not safe(ab['post']): STATS['joint_unsafe']+=1
    g=graph(16); c=census(g,inventory(g)); check('S06',c==dict(exists='UNKNOWN',wlp='UNKNOWN',wp='UNKNOWN',complete=False,yes=0,bad=0)); STATS['unknown']+=1
    g=dict(V=['u'],E=[]); c=census(g,[]); check('S06',c==dict(exists='NO',wlp='YES',wp='NO',complete=True,yes=0,bad=0))
    g=graph(1,2); c=census(g,[]); check('S06',c['wlp']==c['wp']==c['exists']=='UNKNOWN')
    q=req(graph(1,1,0),'inc','a'); p=issue(q)
    for f in [lambda t:t['request'].__setitem__('profile','old'),lambda t:t['request']['graph']['E'][0].__setitem__(4,True),lambda t:t['request'].__setitem__('match','b'),lambda t:t['result']['post']['E'][1].__setitem__(4,2),lambda t:t['result']['post']['E'][0].__setitem__(4,3),lambda t:t['result'].__setitem__('status','REFUSED')]:
        t=deepcopy(p); f(t); check('S06',not verify(q,t)); STATS['mutations']+=1
    q=req(graph(1,1,3),'inc','a'); p=issue(q)
    for f in [lambda t:t['result'].__setitem__('blockers',[]),lambda t:t['result'].__setitem__('blockers',['k0']),lambda t:t['result'].__setitem__('reason','guard')]:
        t=deepcopy(p); f(t); check('S05',not verify(q,t)); STATS['mutations']+=1
    print(json.dumps(dict(profile=PROFILE,status='PASS',counts=COUNTS,total=sum(COUNTS.values()),stats=STATS,limits=dict(vertices=6,edges=12,values='0..16',new_templates=2,cumulative_templates=4,max_steps=2,inventory='inc,double only'),notes=['Dependent checks; finite selected census, no general NAC compiler or invariant proof.','P1 shift reused, no new shift template.','Unknown on value cap or incomplete census; no authority or historical ledger.']),indent=2))

if __name__=='__main__': main()
