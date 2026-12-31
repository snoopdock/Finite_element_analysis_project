"""Exercise the actual S1.103 checked runner on the 50 S1.102 failed controls."""
import csv
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import sys
from unittest.mock import patch
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'2026-12-31_101'))
import routes101 as routes
o = routes.o
routes.historical = False
routes.prior = json.loads((ROOT/'2026-12-31_92/decisions.json').read_bytes())['rows']
candidate = 'decab27391dba76608cffb40091818c676a5a05f'
tree = 'aa322a52c1232fdbcd8cc857dc535a276a8782b6'


def pinned(name, digest):
    data = (ROOT/('2026-12-31_'+name)).read_bytes()
    assert hashlib.sha256(data).hexdigest() == digest
    return data.decode()


positions = json.loads(pinned('93/positions.json','732d30054e6548a95cdda2e9ba2d37e7331e3987cdc9a5285548e5aa7cb2c7a2'))
ledger = pinned('102/disposition.csv','ed9e359d1e520ad130b35718c4b59fd71795bcad4f43144d37000c054fcca85e')
ids = {r['nodeid'] for r in csv.DictReader(ledger.splitlines()) if r['status']=='FAILED'}
assert len(ids)==50 and len(ids & positions.keys())==47


class Controls(o.Observer):
    def pytest_assertion_pass(self,item,lineno,orig,expl):
        pass

    @pytest.hookimpl(tryfirst=True)
    def pytest_pyfunc_call(self,pyfuncitem):
        import test_f2b6_cumulative_extraction_gate as gate
        import test_f2k5d_comparative_feasibility as c
        import test_f2k6_production_traversal as p
        item = pyfuncitem
        k = item.nodeid
        row = self.rows[k]
        oracle = positions.get(k)
        row['attempts'] = []
        locate = c.locate_state
        mapping = 'wrong_mapping' in k
        original = c.obs.check_capture if mapping else c.spec.check_prefix
        before = sys.gettrace(),sys.getprofile()

        def run(mode, target=0):
            receipt = []
            touched = []
            reads = []
            hits = []
            def record(key,value):
                receipt.append([key,json.loads(value)])
            def exercise():
                routes.route(item,record)
            def inject():
                state,source = locate()
                if sys._getframe(2).f_code.co_name == 'effect':
                    old = state.pending
                    reads.append(old.token)
                    if len(reads)==target:
                        assert old.token==oracle[target-1][0] and type(old.token) is int
                        value = {'boolean':False,'missing':None,'wrong':old.token+1}[mode]
                        if mode=='boolean':
                            assert old.token==0
                        touched.append((state,old))
                        state.pending = replace(old,token=value)
                return state,source
            def trace(frame,event,arg):
                if event=='call' and frame.f_code is original.__code__:
                    hits.append(1)
                    if len(hits)==2:
                        local = frame.f_locals
                        if mapping:
                            local['result'] = None
                        else:
                            obs = local['observed']
                            local['observed'] = replace(obs,events=obs.events+(('effect',-1,'extra'),))
            attempt = dict(mode=mode,target=target)
            row['attempts'].append(attempt)
            try:
                if mode=='substitute':
                    sys.settrace(trace)
                with patch.object(c,'locate_state',inject if oracle else locate):
                    attempt['visits'] = gate.s103_checked_route(k,exercise,oracle)
            except gate.OccurrenceTokenError as error:
                assert len(touched)==1 and len(reads)==target
                assert str(error)=={'boolean':'non-integer','missing':'missing','wrong':'wrong position'}[mode]
                attempt['reason'] = str(error)
            except gate.SuccessorControlError as error:
                assert mode=='substitute' and len(hits)==2
                assert str(error)==('C: result binding' if mapping else 'B: ordered candidate/effect events')
                attempt['reason'] = str(error)
            else:
                assert mode=='clean' and receipt
                if oracle:
                    assert reads==[x[0] for x in oracle]==attempt['visits']
                    assert all(type(t) is int for t in reads)
                attempt['receipt'] = receipt
            finally:
                sys.settrace(before[0])
                for state,old in touched:
                    state.pending = old
                    assert state.pending is old
                assert before==(sys.gettrace(),sys.getprofile())
                assert c.locate_state is locate and original is (c.obs.check_capture if mapping else c.spec.check_prefix)
                assert all(getattr(cls,n) is f for (cls,n),f in p.PRODUCTION.items())
                attempt['restored'] = len(touched)
            return attempt

        baseline = run('clean')
        if oracle:
            run('boolean',1)
            run('missing',1)
            for i in range(1,len(oracle)+1):
                run('wrong',i)
        else:
            run('substitute')
        assert run('clean')==baseline
        return True


if __name__=='__main__':
    assert __debug__ and sys.version_info[:2]==(3,11)
    assert o.git('rev-parse','HEAD')==candidate and o.git('rev-parse','HEAD^{tree}')==tree
    plugin = Controls('inner',ids)
    paths = sorted({k.split('::')[0] for k in ids})
    code = pytest.main(['-q','--tb=short','-p','no:cacheprovider','-o','enable_assertion_pass_hook=true',*paths],plugins=[plugin])
    Path(sys.argv[1]).write_text(json.dumps(dict(commit=candidate,tree=tree,rows=plugin.rows,exit=int(code)),sort_keys=True))
    assert not code and set(plugin.rows)==ids and not o.git('status','--porcelain','--untracked-files=no')
    assert all(r['outcomes']==dict(setup='passed',call='passed',teardown='passed') for r in plugin.rows.values())
