"""Reject damaged history, invalid schedules and mismatched candidate evidence."""
from pathlib import Path
import sys
import unittest
from review111 import inputs,review
from verify_candidate import read,verify


class Historical(unittest.TestCase):
    def setUp(self):
        self.base,self.docs=inputs(probe)
        self.now=self.docs['stage']['rows']
        self.old=self.docs['e46']['rows']

    def event(self,site,live=False):
        return next(e for row in (self.now if live else self.old).values()
                    for e in row['events'] if e[1]==site)

    def reject(self,label):
        with self.assertRaisesRegex(ValueError,label):
            review(self.base,self.docs)

    def test_tree(self):
        self.docs['stage']['tree']='0'*40
        self.reject('revision')

    def test_drop(self):
        self.now.popitem()
        self.reject('selection')

    def test_fixture(self):
        next(iter(self.now.values()))['params']=None
        self.reject('fixture')

    def test_order(self):
        self.event('130')[1]='131'
        self.reject('sequence')

    def test_position(self):
        self.event('131')[0]=False
        self.reject('position')

    def test_diagnostic(self):
        self.event('132')[-1]=''
        self.reject('diagnostic')

    def test_blob(self):
        self.event('130')[2][1]=['wrong','wrong']
        self.reject('binding')

    def test_snapshot(self):
        next(r for r in self.now.values() if 'snapshot_blob' in r)['snapshot_blob']='wrong'
        self.reject('snapshot')

    def test_edit_order(self):
        self.event('131')[2][1][0]=1
        self.reject('binding')

    def test_placement(self):
        self.event('131')[2][1][-1]+=1
        self.reject('binding')

    def test_count(self):
        self.event('131')[2][1][-2]=True
        self.reject('binding')

    def test_replacement(self):
        self.event('131')[2][1][3]='wrong'
        self.reject('binding')

    def test_variant(self):
        self.event('132')[2][1][1]='wrong'
        self.reject('binding')

    def test_method(self):
        self.event('133')[2][1][0]='other'
        self.reject('binding')

    def test_body(self):
        self.event('134')[2][1][2]='wrong'
        self.reject('binding')

    def test_residual(self):
        self.event('135')[2][1]=['changed','changed']
        self.reject('binding')

    def test_code(self):
        self.event('136')[2][1][3]=1
        self.reject('binding')

    def test_file(self):
        self.event('136')[2][1][1]='wrong'
        self.reject('binding')

    def test_prefix(self):
        self.event('137',True)[2][1][1]='A: unrelated'
        self.reject('binding')

    def test_origin(self):
        self.event('137',True)[2][1][3]+=1
        self.reject('binding')

    def test_route(self):
        self.event('137',True)[2][0]='unknown'
        self.reject('route')

    def test_schedule(self):
        self.event('131')[2][2].pop()
        self.reject('schedule')

    def test_outcome(self):
        self.event('135')[2][2][0][1]=0
        self.reject('schedule')

    def test_restore(self):
        next(iter(self.now.values()))['restored']=9
        self.reject('restoration')


class Candidate(unittest.TestCase):
    def setUp(self):
        self.old=inputs(probe)[1]['stage']
        self.now=read(replay)

    def reject(self):
        with self.assertRaisesRegex(ValueError,'candidate observations'):
            verify(self.old,self.now)

    def test_revision(self):
        self.now['commit']=self.old['commit']
        self.reject()

    def test_registry(self):
        self.now['registry']=None
        self.reject()

    def test_deleted_route(self):
        self.now['rows'].popitem()
        self.reject()

    def test_duplicate(self):
        events=next(r['events'] for r in self.now['rows'].values() if r['events'])
        events.append(events[-1])
        self.reject()


if __name__=='__main__':
    probe,replay=Path(sys.argv.pop(1)),Path(sys.argv.pop(1))
    unittest.main()
