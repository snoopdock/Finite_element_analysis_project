"""Reject damaged history, invalid schedules and mismatched candidate evidence."""
from pathlib import Path
import sys
import unittest
from review108 import inputs,review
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
        next(r for r in self.old.values() if r['events'])['events'].pop()
        self.reject('order')

    def test_position(self):
        self.event('96')[0]=True
        self.reject('position')

    def test_detail(self):
        self.event('96')[-1]=''
        self.reject('diagnostic')

    def test_alias(self):
        self.event('96')[2][1][2]=False
        self.reject('material')

    def test_shared_input(self):
        self.event('103')[2][1][3]=True
        self.reject('material')

    def test_lost_copy(self):
        self.event('104')[2][1][1]=True
        self.reject('material')

    def test_merged_optional(self):
        self.event('99')[2][1][2]=True
        self.reject('material')

    def test_equal_counts(self):
        self.event('100')[2][1][1][0]='unrelated'
        self.reject('material')

    def test_float(self):
        self.event('97')[2][1][0]=2.0
        self.reject('material')

    def test_payload_type(self):
        self.event('98')[2][1][4][0][3]['variant']=False
        self.reject('material')

    def test_tie_order(self):
        self.event('101')[2][1].reverse()
        self.reject('material')

    def test_tie_evidence(self):
        paths=self.event('101')[2][1]
        paths[1][1][0][3]=paths[0][1][0][3]
        self.reject('material')

    def test_endpoint_order(self):
        self.event('102')[2][1][1].reverse()
        self.reject('material')

    def test_backend(self):
        self.event('99')[2][0]='reference'
        self.reject('backend')

    def test_schedule(self):
        self.event('105')[2][2].pop()
        self.reject('schedule')

    def test_outcome(self):
        self.event('101')[2][2][-1][-1]=1
        self.reject('schedule')

    def test_successor(self):
        event=self.event('100',True)
        event[2][0]='networkx' if event[2][0]!='networkx' else 'scipy'
        self.reject('ordered successor')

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
