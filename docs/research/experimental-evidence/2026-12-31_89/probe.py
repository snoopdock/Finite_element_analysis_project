"""S1.89. Preserve method identity, record uncapped hook text and test exception predicates."""
import json
import os
from pathlib import Path
import sys
import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'2026-12-30_88'))
import unwrapped
o = unwrapped.o
TARGETS = {('test_f2i1_shared_walk_admission.py',203),
           ('test_f2i3a_selector_extraction.py',205)}


def location(frame):
    name = frame.f_code.co_filename
    return [name.removeprefix(str(o.ROOT)+'/'), frame.f_code.co_qualname, frame.f_lineno]


class Probe(o.Observer):
    def trace(self, frame, event, arg):
        if event == 'line' and (Path(frame.f_code.co_filename).name, frame.f_lineno) in TARGETS:
            failure = frame.f_locals['failure']
            error = failure.value
            tb = failure.tb
            frames = []
            while tb:
                frames.append(location(tb.tb_frame)[:2]+[tb.tb_lineno])
                tb = tb.tb_next
            entry = dict(site=location(frame), frames=frames, error=type(error).__qualname__,
                         message=str(error), marker=error is frame.f_locals.get('marker'))
            self.row.setdefault('exceptions',[]).append(entry)
            if self.inject:
                # Alter only the test's captured witness after actual propagation.
                old = failure._excinfo
                replacement = type(error)(str(error) if entry['marker'] else 'S189 changed message')
                assert type(replacement) is type(error) and replacement is not error
                assert (str(replacement)==str(error)) is entry['marker']
                failure._excinfo = (old[0], replacement, old[2])
                assert failure.value is replacement
                entry['injected'] = 'identity' if entry['marker'] else 'message'
        if event=='exception' and arg[0] is AssertionError and (Path(frame.f_code.co_filename).name,frame.f_lineno) in TARGETS:
            self.row.setdefault('rejected',[]).append(location(frame))
        return super().trace(frame,event,arg)

    def pytest_assertion_pass(self,item,lineno,orig,expl):
        frame = sys._getframe(1)
        while frame and not frame.f_code.co_filename.startswith(str(o.TESTS)+'/'):
            frame = frame.f_back
        if frame:
            self.row['events'].append([location(frame)[0],lineno,'pass',expl])


def main(mode, output):
    index = json.loads((HERE.parent/'2026-12-30_88/witnesses.json').read_bytes())
    epoch = mode.removesuffix('_fault')
    inject = mode.endswith('_fault')
    ids = {i for i,v in index.items() if epoch in ('candidate',v['epoch']) and
           (not inject or 'traceback one frame shorter' in v.get('other',{}).values())}
    head,tree = o.git('rev-parse','HEAD'),o.git('rev-parse','HEAD^{tree}')
    if epoch=='candidate':
        assert head==os.environ['CANDIDATE']
        o.current=unwrapped.measure
    else:
        pin=o.ledger(80)['replays'][epoch]['receipt']
        assert (head,tree)==(pin['commit'],pin['tree'])
    assert len(ids)==(8 if inject else dict(e46=62,e54=91,candidate=153)[epoch])
    paths=sorted({i.split('::')[0] for i in ids})
    for path in paths:
        assert o.git('hash-object',path)==o.ledger(85)['catalog']['files'][path]
    Probe.pytest_pyfunc_call=pytest.hookimpl(tryfirst=True)(Probe.pytest_pyfunc_call)
    probe=Probe('inner' if epoch=='candidate' else epoch,ids)
    probe.inject=inject
    code=pytest.main(['-q','--tb=short','-p','no:cacheprovider','-o','enable_assertion_pass_hook=true',*paths],plugins=[probe])
    Path(output).write_text(json.dumps(dict(commit=head,tree=tree,mode=mode,rows=probe.rows,
        sources=probe.sources,exit=int(code)),sort_keys=True))
    assert not o.git('status','--porcelain','--untracked-files=no')
    assert set(probe.rows)==ids and int(code)==int(inject)
    for row in probe.rows.values():
        assert row['outcomes']==dict(setup='passed',call='failed' if inject else 'passed',teardown='passed')
        assert not row.get('missing')
        if inject:
            witness,=row['exceptions']
            assert row['rejected']==[witness['site']] and witness['injected']
            assert 'AssertionError' in row['failure'] or 'assert ' in row['failure']


if __name__=='__main__':
    main(*sys.argv[1:])
