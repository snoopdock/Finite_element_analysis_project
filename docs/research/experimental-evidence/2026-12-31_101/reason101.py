"""Distinguish the intended failure from another assertion with the same prefix."""
from dataclasses import replace
from pathlib import Path
import json
import sys
import pytest
import routes101 as routes  # uses REVIEW_ROOT from the checkout

o = routes.o
routes.historical = False
routes.prior = json.loads((routes.ROOT/'2026-12-31_92/decisions.json').read_bytes())['rows']


class Reasons(o.Observer):
    def pytest_assertion_pass(self,item,lineno,orig,expl):
        pass

    @pytest.hookimpl(tryfirst=True)
    def pytest_pyfunc_call(self,pyfuncitem):
        k = pyfuncitem.nodeid
        mapping = 'wrong_mapping' in k
        name,line = ('check_capture',329) if mapping else ('check_prefix',345)
        module = 'test_f2k5b_occurrence_observation.py' if mapping else 'test_f2k5a_reference_qualification.py'
        path = str(o.TESTS/module)
        row = self.rows[k]
        row['attempts'] = []
        for inject in (False,True,False):
            hits,errors = [],[]
            def trace(f,event,arg):
                if event=='call':
                    if f.f_code.co_filename==path:
                        return trace
                    return
                if event=='line' and f.f_lineno==line and f.f_code.co_name==name:
                    hits.append(line)
                    if inject and len(hits)==2:
                        local = f.f_locals
                        if mapping:
                            local['result'] = None
                        else:
                            obs = local['observed']
                            local['observed'] = replace(obs,events=obs.events+(('effect',-1,'extra'),))
                if event=='exception' and arg[0] is AssertionError:
                    errors.append([f.f_code.co_name,f.f_lineno,str(arg[1]).splitlines()[0]])
                return trace
            before = sys.gettrace(),sys.getprofile()
            try:
                sys.settrace(trace)
                routes.route(pyfuncitem,lambda *args:None)
            finally:
                sys.settrace(before[0])
                assert before==(sys.gettrace(),sys.getprofile())
            assert len(hits)>=2 and errors
            row['attempts'].append([inject,hits,errors])
        clean,bad,again = row['attempts']
        assert clean==again
        actual = 'C: result binding' if mapping else 'B: ordered candidate/effect events'
        assert [name,line,actual] in bad[2] and [name,line,actual] not in clean[2]
        return True


if __name__=='__main__':
    assert __debug__ and o.git('rev-parse','HEAD')==routes.PINS['stage']
    ids = {k for k in routes.prior if k.endswith(('p7_wrong_mapping-B]','control_p7_wrong_mapping]','mutation_false_exact_cap]'))}
    assert len(ids)==3
    plugin = Reasons('inner',ids)
    paths = sorted({k.split('::')[0] for k in ids})
    code = pytest.main(['-q','--tb=short','-p','no:cacheprovider','-o','enable_assertion_pass_hook=true',*paths],plugins=[plugin])
    Path(sys.argv[1]).write_text(json.dumps(plugin.rows,sort_keys=True))
    assert not code
