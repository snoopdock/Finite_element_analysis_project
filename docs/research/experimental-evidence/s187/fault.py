"""Measure the 18 fault source discrepancies separately. Preserve the initial adverse outcomes."""
from contextlib import ExitStack, nullcontext
from unittest.mock import patch
from pathlib import Path
import json
import os
import sys
import pytest
import observe as o


def probe(item, record):
    import test_f2k6_production_traversal as prior
    c,k=prior.candidate,prior.kernel
    prior.verify_historical_sources()
    # No intervening frame with a local named state, no last-seen fallback.
    with patch.object(c.selectors,'old_source',prior.inverse_selector), \
         patch.object(c.mut,'baseline_source',lambda:prior.PINNED_SOURCES[c.REFERENCE]), \
         patch.object(c,'neutral',k), patch.object(c.mut,'fault_state',c.actual_fault_state):
        return direct(item,record)


if __name__=='__main__':
    direct=o.current
    o.current=probe
    o.Observer.pytest_pyfunc_call=pytest.hookimpl(tryfirst=True)(o.Observer.pytest_pyfunc_call)
    ids=set(json.loads(Path(__file__).with_name('residual.json').read_bytes()))
    ids={i for i in ids if any(t in i for t in ('exclusion_C_', 'p8_effect_', 'p8_final_reference'))}
    assert len(ids)==18 and all(o.ledger(85)['catalog']['audit'][i][1]=='composite' for i in ids)
    assert o.git('rev-parse','HEAD')==os.environ['CANDIDATE']
    assert not o.git('status','--porcelain','--untracked-files=no')
    plugin=o.Observer('inner',ids)
    paths=sorted({i.split('::')[0] for i in ids})
    code=pytest.main(['-q','--tb=no','-p','no:cacheprovider','-o','enable_assertion_pass_hook=true',*paths],plugins=[plugin])
    assert not o.git('status','--porcelain','--untracked-files=no')
    Path(sys.argv[1]).write_text(json.dumps(dict(commit=o.git('rev-parse','HEAD'),tree=o.git('rev-parse','HEAD^{tree}'),
        python=sys.version,rows=plugin.rows,sources=plugin.sources,exit=int(code)),sort_keys=True))
    assert code==0 and set(plugin.rows)==ids
    for row in plugin.rows.values():
        assert row['outcomes']['setup']==row['outcomes']['teardown']=='passed'
        assert row['outcomes']['call'] in ('passed','failed') and not row.get('missing')
