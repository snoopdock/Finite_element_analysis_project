"""Reject damaged history, invalid schedules and mismatched candidate evidence."""
from pathlib import Path
import sys
import unittest
from review110 import inputs,review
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
        self.event('123')[1]='124'
        self.reject('sequence')

    def test_position(self):
        self.event('123')[0]=True
        self.reject('position')

    def test_diagnostic(self):
        self.event('124')[-1]=''
        self.reject('diagnostic')

    def test_swapped_positions(self):
        positions=self.event('123')[2][2]
        positions[0],positions[1]=positions[1],positions[0]
        self.reject('binding')

    def test_token(self):
        self.event('124')[2][2][0][0][0][0]=False
        self.reject('binding')

    def test_payload(self):
        self.event('124')[2][2][0][0][1][4]['variant']=False
        self.reject('binding')

    def test_reference(self):
        self.event('124')[2][2][0][0][2][-1][-1]=1
        self.reject('binding')

    def test_raw_call(self):
        self.event('124')[2][2][0].clear()
        self.reject('binding')

    def test_delivery(self):
        self.event('124')[2][2][1].clear()
        self.reject('binding')

    def test_walk_counter(self):
        self.event('125')[2][2][0]=False
        self.reject('binding')

    def test_prior_attempt(self):
        self.event('126')[2][2][0]=True
        self.reject('binding')

    def test_failure(self):
        self.event('127')[2][2][1]=2
        self.reject('binding')

    def test_success(self):
        self.event('128',True)[2][2][0]=1.0
        self.reject('binding')

    def test_read(self):
        self.event('129')[2][2][2]=[['x',[]]]
        self.reject('binding')

    def test_bypass(self):
        self.event('129')[2][2][0].reverse()
        self.reject('binding')

    def test_backend(self):
        self.event('124')[2][0]='scipy'
        self.reject('route')

    def test_mode(self):
        self.event('127')[2][1]='unknown'
        self.reject('route')

    def test_schedule(self):
        self.event('124')[2][3].pop()
        self.reject('schedule')

    def test_outcome(self):
        self.event('125')[2][3][0][-1]=0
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
