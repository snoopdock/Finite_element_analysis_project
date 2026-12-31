"""Attack the join after the outer file digests have been checked."""
from pathlib import Path
import sys
import unittest
from review104 import inputs, review


class Controls(unittest.TestCase):
    def setUp(self):
        self.base,self.sources,self.docs = inputs(*paths)
        self.live = self.docs['stage']['rows']
        self.old = self.docs['e54']['rows']
        self.pair = next(k for k,r in self.old.items()
                         if sum(s=='195' and 'historical-A' in v[0] for _,s,v,*_ in r['events'])==12)

    def reject(self,why):
        with self.assertRaisesRegex(ValueError,why):
            review(self.base,self.sources,self.docs)

    def test_move(self):
        events = self.old[self.pair]['events']
        events[0],events[1] = events[1],events[0]
        self.reject('occurrence order')

    def test_missing(self):
        self.live.pop(self.pair)
        self.reject('selection')

    def test_duplicated_successor(self):
        self.live[self.pair]['events'] *= 2
        self.reject('paired multiplicity')

    def test_wrong_code(self):
        self.live[self.pair]['events'][0][2][1]='changed'
        self.reject('paired multiplicity')

    def test_bad_fixture(self):
        self.live[self.pair]['params']={}
        self.reject('fixture')

    def test_source_transfer(self):
        path = next(iter(self.sources['stage']))
        self.sources['stage'][path]['residual']=self.sources['e54'][path]['residual']
        self.reject('residual drift')

    def test_aliased_rejection(self):
        next(x for x in self.old[self.pair]['events'] if x[1]=='195')[3]=True
        self.reject('adverse count')

    def test_lost_rewrite_challenge(self):
        next(x for x in self.old[self.pair]['events'] if x[1]=='187')[3]=1
        self.reject('adverse count')

    def test_args(self):
        next(x for x in self.old[self.pair]['events'] if x[1]=='337')[2][-1]='wrong'
        self.reject('frozen signature')

    def test_registry(self):
        self.docs['stage']['registry'].popitem()
        self.reject('registered code')

    def test_explanation(self):
        self.old[self.pair]['events'][0][-1]='changed'
        self.reject('historical explanation')


if __name__=='__main__':
    paths=list(map(Path,sys.argv[1:3]))
    del sys.argv[1:3]
    unittest.main()
