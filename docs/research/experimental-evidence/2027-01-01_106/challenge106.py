"""Negative controls for historical joins and complete-record comparisons."""
import sys
import unittest
from pathlib import Path
from review106 import inputs, review
from verify_candidate import read, verify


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
        self.event('72')[0]=True
        self.reject('position')

    def test_detail(self):
        self.event('73')[-1]=''
        self.reject('diagnostic')

    def test_helper(self):
        self.event('74')[3].pop()
        self.reject('helper checks')

    def test_count(self):
        self.event('72')[2][2]=True
        self.reject('challenge schedule')

    def test_alias(self):
        self.event('73')[2][3]['payload']=1
        self.reject('coercion')

    def test_keyed(self):
        self.event('74')[2][0]='scipy'
        self.reject('keyed')

    def test_sparse(self):
        self.event('75')[2][0]='networkx'
        self.reject('sparse')

    def test_successor(self):
        self.event('91',True)[2][1]='0'*64
        self.reject('ordered successor')

    def test_restore(self):
        next(iter(self.now.values()))['restored']=9
        self.reject('restoration')


class Candidate(unittest.TestCase):
    def setUp(self):
        self.old=inputs(probe)[1]['stage']
        self.now,self.rows=read(replay)

    def reject(self,label):
        with self.assertRaisesRegex(ValueError,label):
            verify(self.old,self.now,self.rows)

    def test_token(self):
        self.rows[0][3]=False
        self.reject('token')

    def test_outcome(self):
        self.rows[0][-1]=0
        self.reject('schedule')

    def test_field(self):
        self.rows[4][5]='other'
        self.reject('schedule')

    def test_binding(self):
        self.rows[0][1]=-1
        self.reject('binding')

    def test_duplicate(self):
        self.rows.extend(self.rows[:5])
        self.reject('binding')

    def test_truncated(self):
        self.rows.pop()
        self.reject('schedule')

    def test_revision(self):
        self.now['commit']=self.old['commit']
        self.reject('candidate observations')


if __name__=='__main__':
    probe,replay=Path(sys.argv.pop(1)),Path(sys.argv.pop(1))
    unittest.main()
