"""Recover the original replay query IDs and observe admission non-entry."""
import json
import sys
import os
from pathlib import Path
from unittest.mock import patch
from contextlib import contextmanager
import observe as o
import test_f2k6_production_traversal as prior
import test_f2k6c3_consumer_conformance as consumer

c,k=prior.candidate,prior.kernel
out=dict(commit=o.git('rev-parse','HEAD'),tree=o.git('rev-parse','HEAD^{tree}'),rows={})
assert out['commit']==os.environ['CANDIDATE']
prior.verify_historical_sources()
for label,fn,args in [(s,f,a) for s,f,a in prior.FOCUSED if s.startswith(('admission_fault_','replay_'))]:
    row=out['rows'][label]={}
    @contextmanager
    def measured(architecture):
        assert architecture=='B'
        with consumer.observe_drives() as calls, patch.object(k.State,'__init__',autospec=True,
                side_effect=original) as init:
            yield {},counts
        row.update(drives=[consumer.describe(r) for r in calls],states=init.call_count)
        counts.update(state=init.call_count,driver_B=len(calls))
    def reach(architecture,r):
        assert r is counts and r['driver_B']==r['state']==1 and row['drives'][0]['examined']==3
    def receipt(record,architecture,key,sources,r,payload):
        assert key==label
        row['payload']=payload
    counts={}
    original=k.State.__init__
    with patch.object(c,'installed',measured),patch.object(c,'assert_reach',reach),patch.object(c,'receipt',receipt),patch.object(c.selectors,'old_source',prior.inverse_selector):
        fn('B',*args,None)
    print(label,row['states'])
assert len(out['rows'])==5 and not o.git('status','--porcelain','--untracked-files=no')
Path(sys.argv[1]).write_text(json.dumps(out,sort_keys=True))
