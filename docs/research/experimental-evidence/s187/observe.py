"""Read-only OI-12 instrumented review. Run from a clean measured checkout."""
import ast
import dataclasses
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path.cwd()
TESTS = ROOT/'tests/structural_organization'
BASE = Path(os.environ["REVIEW_ROOT"]).resolve()
sys.path[:0] = [str(ROOT), str(TESTS)]


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True).strip()


def ledger(n):
    return json.loads(next((BASE/'docs/audit-engine').glob(f'AE-46-S1.{n}-*.json')).read_bytes())


def require(ok, message):
    if not ok:
        raise ValueError(message)


def encode(x):
    if x is None or type(x) in (str,int,float,bool):
        return x
    if isinstance(x, (tuple,list)):
        return [type(x).__name__,[encode(v) for v in x]]
    if isinstance(x,dict):
        return {str(k):encode(v) for k,v in x.items()}
    if callable(x):
        return getattr(x,"__module__","")+"."+getattr(x,"__qualname__",type(x).__name__)
    if dataclasses.is_dataclass(x):
        return [type(x).__name__,encode(dataclasses.asdict(x))]
    return [type(x).__name__,str(x)]


def current(item, record):
    """Invoke an inner predicate on the current checkout without installing prototypes."""
    p = item.callspec.params
    label, fn, args = p['label'], p['procedure'], p['args']
    import test_f2k5d_comparative_feasibility as c
    if label.startswith('control_'):
        label, fn, args = args
    if 'architecture' in p or p['label'].startswith('control_'):
        return fn(*args,record_testsuite_property=record)
    if label.startswith(('p6_', 'native_')) and len(args)==3:
        return c.obs.test_p6_forwarding_observer_noninterference(*args, record)
    if label.startswith('selector_'):
        return c.selectors.test_actual_reference_matches_inverse(*args,record)
    if label.startswith('admission_fault_'):
        if args[0]=='selector_exception_identity':
            return c.selectors.test_fresh_mutable_set_and_original_exception_identity()
        return c.selectors.test_failed_prior_phase_never_prepares(*args)
    if label.startswith(('depth_','precedence_')):
        f = c.admission.test_direct_legacy_depth_domain if label.startswith('depth_') else c.admission.test_reference_competing_fault_precedence
        return f(*args[0],record_testsuite_property=record)
    if label.startswith('igraph_'):
        return item.module.prior.test_real_igraph_local_occurrence_and_parity(*args,record)
    if label.startswith(('container_','override_','cap_')) or label=='adjacency_append':
        comp = item.module.comp
        if label.startswith('container_'):
            rows = comp.rows_for(comp.Legacy(comp.graph()))
            require(type(rows) is list,'legacy container')
            comp.char.change(rows,args[0],lambda row:row[1])
            actual = [r[1] for r in rows]
            tokens = [comp.kernel.token_at(rows,i) for i in range(len(rows))]
            record('container',json.dumps([actual,tokens]))
            require(actual==['bcd'[i] for i in args[1]] and tokens==[None]*len(rows),'container content')
            return
        cap = args[0] if label.startswith('cap_') else None
        name = args[0] if label.startswith('override_') else 'append'
        adjacency = label=='adjacency_append'
        plain = comp.char.exercise(name,plain=True,cap=cap,adjacency=adjacency)
        actual = comp.char.exercise(name,cap=cap,adjacency=adjacency)
        result,effects,tokens,error = actual
        record('extension',json.dumps(encode([effects,tokens,error,getattr(result,'stop_reason',None)])))
        require(actual==plain and error is None and result is not None,'extension parity')
        require(tokens==[(None,n) for n in effects],'untagged effects')
        if cap:
            require(result.examined_edges==cap and result.stop_reason=='max_traversal_steps','cap')
        if label.startswith('override_'):
            require(effects==['bcd'[i] for i in args[1]],'override order')
        return
    raise LookupError('no independent route')


class Observer:
    def __init__(self, mode, ids):
        self.mode, self.ids = mode, ids
        self.rows, self.sources = {}, {}

    def pytest_collection_modifyitems(self, session, config, items):
        keep = [i for i in items if i.nodeid in self.ids]
        require(sorted(i.nodeid for i in keep)==sorted(self.ids),'selection drift')
        config.hook.pytest_deselected(items=[i for i in items if i.nodeid not in self.ids])
        items[:] = keep
        for item in keep:
            self.rows[item.nodeid] = dict(params=encode(item.callspec.params),events=[],calls=[],receipts=[],outcomes={})

    def pytest_runtest_logreport(self, report):
        self.rows[report.nodeid]['outcomes'][report.when]=report.outcome
        if report.failed:
            self.rows[report.nodeid]['failure']=str(report.longrepr)[-1800:]

    def source(self, path):
        if path not in self.sources:
            b=(ROOT/path).read_bytes()
            self.sources[path]=dict(blob=git('hash-object',path),sites={
                str(n.lineno):ast.unparse(n) for n in ast.walk(ast.parse(b))
                if isinstance(n,ast.Assert) or (isinstance(n,ast.Call) and
                isinstance(n.func,ast.Attribute) and n.func.attr in ('raises','fail'))})
        return self.sources[path]

    def trace(self, frame, event, arg):
        if event=='call':
            name=frame.f_code.co_filename
            if not name.startswith(str(TESTS)+'/'):
                return None
            path=name[len(str(ROOT))+1:]
            self.source(path)
            self.row['calls'].append([path,frame.f_code.co_qualname,frame.f_code.co_firstlineno])
        elif event=='line':
            path=frame.f_code.co_filename[len(str(ROOT))+1:]
            if str(frame.f_lineno) in self.sources[path]['sites']:
                self.row['events'].append([path,frame.f_lineno,'entered'])
        return self.trace

    def pytest_assertion_pass(self,item,lineno,orig,expl):
        frame=sys._getframe(1)
        while frame and not frame.f_code.co_filename.startswith(str(TESTS)+'/'):
            frame=frame.f_back
        if frame:
            self.row['events'].append([frame.f_code.co_filename[len(str(ROOT))+1:],lineno,'pass',expl[:1200]])

    def pytest_pyfunc_call(self, pyfuncitem):
        item=pyfuncitem
        self.row=self.rows[item.nodeid]
        def record(key,value):
            self.row['receipts'].append([key,json.loads(value)])
        before=sys.gettrace()
        try:
            sys.settrace(self.trace)
            if self.mode=='inner':
                try:
                    current(item,record)
                except LookupError as exc:
                    if exc.args!=('no independent route',):
                        raise
                    self.row['missing']=True
            else:
                item.obj(**item.callspec.params,record_testsuite_property=record)
        finally:
            sys.settrace(before)
        return True


def run(mode, output):
    import pytest
    Observer.pytest_pyfunc_call=pytest.hookimpl(tryfirst=True)(Observer.pytest_pyfunc_call)
    cat=ledger(85)['catalog']
    r5=ledger(80)
    ids={k for k,v in cat['audit'].items() if v[1]=='composite'}
    require(len(ids)==336,'cohort')
    head=git('rev-parse','HEAD')
    tree=git('rev-parse','HEAD^{tree}')
    if mode in ('e46','e54'):
        pin=r5['replays'][mode]['receipt']
        require((head,tree)==(pin['commit'],pin['tree']),'historical source')
        ids={k for k in ids if r5['cases'][k][2]==mode}
    else:
        require(mode in ('current','inner') and ROOT==BASE and head==os.environ['CANDIDATE'],'candidate')
    paths=sorted({k.split('::')[0] for k in ids})
    for p in paths:
        require(git('hash-object',p)==cat['files'][p],p)
    check=lambda:require(not git('status','--porcelain','--untracked-files=no'),'dirty tree')
    check()
    observer=Observer(mode,ids)
    code=pytest.main(['-q','--tb=no','-p','no:cacheprovider','-o','enable_assertion_pass_hook=true',*paths],plugins=[observer])
    check()
    Path(output).write_text(json.dumps(dict(mode=mode,commit=head,tree=tree,python=sys.version,
        sources=observer.sources,rows=observer.rows,exit=int(code)),sort_keys=True))
    require(code in (0,1) and set(observer.rows)==ids,'invalid pytest session')
    for key,row in observer.rows.items():
        phases=row['outcomes']
        require(phases.get('setup')==phases.get('teardown')=='passed' and phases.get('call') in ('passed','failed'),key)
    if mode in ('e46','e54'):
        require(code==0,'historical failure')


if __name__=='__main__':
    run(*sys.argv[1:])
