"""Reject damaged history, invalid schedules and mismatched candidate evidence."""
from pathlib import Path
import sys
import unittest
from review107 import inputs,review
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
        self.event('92')[0]=True
        self.reject('position')

    def test_detail(self):
        self.event('93')[-1]=''
        self.reject('diagnostic')

    def test_direction(self):
        self.event('93')[2][2][1][0][1][1]='wrong'
        self.reject('direction')

    def test_ordinal(self):
        self.event('93')[2][2][1][1][1][1]=False
        self.reject('ordinal')

    def test_index(self):
        self.event('94')[2][1]=False
        self.reject('index')

    def test_selector(self):
        self.event('94')[2][2][1][0][1][0]='list'
        self.reject('selector')

    def test_batches(self):
        self.event('95')[2][2][1][0][1]=['tuple',[]]
        self.reject('reference')

    def test_backend(self):
        self.event('95')[2][0]='networkx'
        self.reject('route')

    def test_schedule(self):
        self.event('95')[2][3].pop()
        self.reject('schedule')

    def test_alias(self):
        self.event('95')[2][3][-1][-1]=1
        self.reject('schedule')

    def test_successor(self):
        self.event('92',True)[2][2][1][-1][1][1]='other-root'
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
