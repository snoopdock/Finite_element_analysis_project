"""Reject damaged history, invalid schedules and mismatched candidate evidence."""
from pathlib import Path
import sys
import unittest
from review109 import inputs,review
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
        self.event('107')[1]='109'
        self.reject('sequence')

    def test_boolean_position(self):
        self.event('107')[0]=True
        self.reject('position')

    def test_diagnostic(self):
        self.event('107')[-1]=''
        self.reject('diagnostic')

    def test_local_return(self):
        self.event('109')[2][2][0]='fault'
        self.reject('binding')

    def test_fault(self):
        self.event('108')[2][2][1]='tuple'
        self.reject('binding')

    def test_bool_zero(self):
        self.event('107')[2][2][0]=False
        self.reject('binding')

    def test_bool_one(self):
        self.event('113')[2][2][1]=True
        self.reject('binding')

    def test_accounting(self):
        self.event('114')[2][2][0]=1
        self.reject('binding')

    def test_parity_call(self):
        self.event('110')[2][2][1]=0
        self.reject('binding')

    def test_iterator(self):
        self.event('111')[2][2][0]=None
        self.reject('binding')

    def test_selector(self):
        self.event('112')[2][2][0]=['S']
        self.reject('binding')

    def test_engine(self):
        self.event('115')[2][2][0]=1
        self.reject('binding')

    def test_swap_selectors(self):
        row=next(r for k,r in self.old.items() if 'consumer_reference_IMPACT' in k)
        a,b=[e[2] for e in row['events'] if e[1]=='116']
        a[2],b[2]=b[2],a[2]
        self.reject('binding')

    def test_walk_count(self):
        self.event('117')[2][2][0]=0
        self.reject('binding')

    def test_backend(self):
        self.event('118')[2][0]='invalid'
        self.reject('route')

    def test_evidence(self):
        self.event('119')[2][2][1][0]='wrong'
        self.reject('binding')

    def test_vacuous(self):
        self.event('120')[2][2][1]=[]
        self.reject('binding')

    def test_joint_replacement(self):
        data=self.event('120')[2][2]
        data[0]='wrong'
        data[1]=['wrong']*len(data[1])
        self.reject('binding')

    def test_memory(self):
        self.event('121')[2][2][0]=False
        self.reject('binding')

    def test_length(self):
        self.event('122',True)[2][2][1]=1.0
        self.reject('binding')

    def test_omission(self):
        self.event('116')[2][3].pop()
        self.reject('schedule')

    def test_outcome(self):
        self.event('119')[2][3][-1][1]=1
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
