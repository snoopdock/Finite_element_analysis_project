"""Read-only S1.91 installer, execution and restoration census."""
from collections import Counter
import dis
import hashlib
import json
from pathlib import Path
import sys
import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'s187'))
import observe as o


class Census(o.Observer):
    def pytest_pyfunc_call(self,pyfuncitem):
        import test_f2k5d_comparative_feasibility as c
        row=self.rows[pyfuncitem.nodeid]
        saved={(cls,name):getattr(cls,name) for _,cls,names in c.CLASSES.values() for name in names}
        row.update(calls=Counter(),installations=[],compiled=[],pairs=[],checks=[])
        compiled={}
        def record(name,value):
            row['receipts'].append([name,json.loads(value)])
        def profile(frame,event,arg):
            if event not in ('call','return'):
                return
            code=frame.f_code
            path=code.co_filename
            if event=='call':
                if id(code) in compiled and compiled[id(code)] is code:
                    row['calls'][path]+=1
                return
            if not path.startswith(str(o.TESTS)+'/'):
                return
            if code.co_name=='compile_method' and callable(arg):
                compiled[id(arg.__code__)]=arg.__code__
                row['compiled'].append([arg.__code__.co_filename,
                    hashlib.sha256(frame.f_locals['source'].encode()).hexdigest()])
            if code.co_name in ('installed','production_observed') and dis.opname[code.co_code[frame.f_lasti]]=='YIELD_VALUE':
                changed=sorted(cls.__name__+'.'+name for (cls,name),fn in saved.items()
                               if getattr(cls,name) is not fn)
                row['installations'].append([Path(path).name,code.co_name,changed])
            if code.co_name=='test_u_reapply_comparative_controls':
                for label in ('baseline','actual'):
                    for name,raw in frame.f_locals.get(label,[]):
                        row['pairs'].append([label,name,hashlib.sha256(raw.encode()).hexdigest(),json.loads(raw)])
        previous=sys.getprofile()
        self.row=row
        try:
            sys.setprofile(profile)
            pyfuncitem.obj(**pyfuncitem.callspec.params,record_testsuite_property=record)
        finally:
            sys.setprofile(previous)
            row['restored']=all(getattr(cls,name) is fn for (cls,name),fn in saved.items())
        return True

    def pytest_assertion_pass(self,item,lineno,orig,expl):
        frame=sys._getframe(1)
        while frame and not frame.f_code.co_filename.startswith(str(o.TESTS)+'/'):
            frame=frame.f_back
        if frame:
            self.row['checks'].append([Path(frame.f_code.co_filename).name,lineno])


if __name__=='__main__':
    o.Observer=Census
    o.run(*sys.argv[1:])
