"""S1.101. Exercise one assertion visit per challenge on CPython 3.11."""
from dataclasses import replace
import csv
import re
import json
from pathlib import Path
import sys
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'2026-12-31_90'))
import probe
import supplement
o = probe.o
probe.MODE = 'clean'
PINS = dict(e46='0ecdc677975285aa7f032a6603ffc9ae60316fb1',
            e54='1a169dfbd543458676b499a22d96b5e1cbeccfa2',
            measured='7bc0961fbb92ae975de4c3acca74195460813baa',
            stage='9c9bc3f370de3aba213263d14f45add439778145')


def route(item, record):
    scope = prior[item.nodeid]['scope']
    if historical:
        return item.obj(**item.callspec.params,record_testsuite_property=record)
    return {'receiver pairs': probe.observe,'mutation': supplement.probe,
            'registered methods':probe.unwrapped.measure,
            'producer receipt':probe.measure.measure}[scope](item,record)


class Monitor(o.Observer):
    def pytest_assertion_pass(self,item,lineno,orig,expl):
        f = sys._getframe(1)
        while f and not f.f_code.co_filename.startswith(str(o.TESTS)+'/'):
            f = f.f_back
        if f and (f.f_code.co_filename,lineno) in sites:
            site = sites[f.f_code.co_filename,lineno]
            self.entered.discard((f,site))
            self.log['passed'].append(site)
            self.log['pass_indices'].append(len(self.log['visits']))

    def trace(self,f,event,arg):
        code = f.f_code
        if event == 'call':
            if code in self.methods:
                obj = f.f_locals[code.co_varnames[0]]
                self.log['calls'].append([self.methods[code],type(obj).__name__,
                                          self.policy(obj),sys.getprofile() is not None])
            if code in self.kernel:
                self.log['calls'].append([self.kernel[code]])
            if code.co_name == 'projection_equal' and code.co_filename.endswith('/optional_backend_support.py'):
                if f.f_back.f_code is not code:
                    self.log['calls'].append(['projection',Path(f.f_back.f_code.co_filename).name,f.f_back.f_lineno])
            if code.co_filename in files and not code.co_name.startswith('<'):
                return self.trace
            return
        site = sites.get((code.co_filename,f.f_lineno))
        if site and event == 'line':
            if (f,site) in self.entered:
                return self.trace
            self.entered.add((f,site))
            self.log['visits'].append([site,len(self.log['calls']),code.co_qualname])
            if len(self.log['visits']) == self.log['target']:
                local = f.f_locals
                if site == '63':
                    value = local['observed']
                    local['observed'] = replace(value,events=value.events+(('effect',-1,'extra'),))
                else:
                    assert local['result'] is not None
                    local['result'] = None
                self.log['injected'] = site
        if site and event == 'exception' and arg[0] is AssertionError:
            self.entered.discard((f,site))
            self.log['rejected'].append(site)
            self.log['reject_indices'].append(len(self.log['visits']))
        return self.trace

    @pytest.hookimpl(tryfirst=True)
    def pytest_pyfunc_call(self,pyfuncitem):
        import test_f2k5d_comparative_feasibility as c
        saved = {(cls,n):getattr(cls,n) for _,cls,names in c.CLASSES.values() for n in names}
        self.methods,self.kernel = {},{}
        if not historical:
            import test_f2k6_production_traversal as p
            import test_f2k6b2_correction_candidates as comp
            self.policy = comp.walk._binding_policy
            self.methods = {fn.__code__:cls.__name__+'.'+name for (cls,name),fn in p.PRODUCTION.items()}
            k = p.kernel
            self.kernel = {fn.__code__:fn.__qualname__ for fn in
                           [k.State.__init__,k.State.begin,k.State.commit,k.drive]}
            saved.update({(k,'drive'):k.drive,(k.State,'begin'):k.State.begin,
                          (k.State,'commit'):k.State.commit,(comp,'installed'):comp.installed})
        saved[c,'installed'] = c.installed
        row = self.rows[pyfuncitem.nodeid]
        row['attempts'] = []
        def run(target):
            self.entered = set()
            self.log = log = dict(target=target,calls=[],visits=[],passed=[],pass_indices=[],rejected=[],reject_indices=[],injected=None)
            row['attempts'].append(log)
            previous = sys.gettrace(),sys.getprofile()
            receipts = []
            def record(name,value):
                receipts.append([name,json.loads(value)])
            try:
                sys.settrace(self.trace)
                route(pyfuncitem,record)
                log['outcome'] = 'returned'
            except AssertionError:
                log['outcome'] = 'assertion'
                if not target or not log['rejected']:
                    raise
            finally:
                sys.settrace(previous[0])
                self.entered.clear()
                log['restored'] = (previous == (sys.gettrace(),sys.getprofile()) and
                                   all(getattr(cls,n) is fn for (cls,n),fn in saved.items()))
                assert log['restored']
            if not target:
                def canonical(value):
                    raw = json.dumps(value,sort_keys=True)
                    if pyfuncitem.nodeid.endswith('[mutation_fifo_to_lifo]'):
                        raw = re.sub(r'(?<=generator object check_math\.<locals>\.<genexpr> at )0x[0-9a-f]+(?=>)', '@address',raw)
                    return raw
                if len(row['attempts'])==1:
                    row['receipts'] = receipts
                else:
                    row['replayed'] = receipts
                    assert canonical(row['receipts']) == canonical(receipts)
            return log
        clean = run(0)
        for i in clean['pass_indices']:
            run(i)
        run(0)
        return True


if __name__ == '__main__':
    epoch,out = sys.argv[1:]
    assert __debug__ and sys.version_info[:2] == (3,11)
    historical = epoch in ('e46','e54')
    assert o.git('rev-parse','HEAD') == PINS[epoch]
    prior = json.loads((ROOT/'2026-12-31_92/decisions.json').read_bytes())['rows']
    sites = {}
    with (ROOT/'2026-12-31_100/coverage.csv').open() as stream:
        for r in csv.DictReader(stream):
            if r['site'] in ('47','63','91'):
                assert o.git('hash-object',r['file']) == r['blob']
                sites[str(o.ROOT/r['file']),int(r['line'])] = r['site']
    files = {x[0] for x in sites}
    ids = {k for k,r in prior.items() if (r['epoch']==epoch if historical else r['scope']!='historical E')}
    plugin = Monitor(epoch,ids)
    paths = sorted({k.split('::')[0] for k in ids})
    code = pytest.main(['-q','--tb=short','-p','no:cacheprovider','-o','enable_assertion_pass_hook=true',*paths],plugins=[plugin])
    Path(out).write_text(json.dumps(dict(commit=PINS[epoch],tree=o.git('rev-parse','HEAD^{tree}'),
        epoch=epoch,rows=plugin.rows,exit=int(code)),sort_keys=True))
    assert not o.git('status','--porcelain','--untracked-files=no')
    assert not code and set(plugin.rows)==ids
