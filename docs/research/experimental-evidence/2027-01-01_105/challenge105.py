"""Negative checks behind the outer evidence digest."""
import sys
import unittest
from pathlib import Path
from review105 import inputs,review


class Controls(unittest.TestCase):
    def setUp(self):
        self.baseline,self.docs=inputs(probe)
        self.stage=self.docs['stage']['rows']
        self.old=next(iter(self.docs['e46']['rows'].values()))
        self.events={x[1]:x for x in self.old['events']}

    def reject(self,label):
        with self.assertRaisesRegex(ValueError,label):
            review(self.baseline,self.docs)

    def test_lost_visit(self):
        self.old['events'].pop()
        self.reject('order')

    def test_no_change(self):
        row=self.events['191'][2]
        row[3]=row[2]
        self.reject('unchanged edit')

    def test_signature(self):
        self.events['192'][2][4]='wrong'
        self.reject('signature')

    def test_prefix(self):
        self.events['193'][2][6:]=['same error']*2
        self.reject('admission')

    def test_module(self):
        self.events['194'][2][-1]='wrong'
        self.reject('residual')

    def test_class_cell(self):
        self.events['197'][2][1]='other'
        self.reject('paired cells')

    def test_restored_set(self):
        self.events['198'][2].pop()
        self.reject('saved set')

    def test_unwind(self):
        self.docs['e54']['unwind']['U']=0
        self.reject('exception unwind')

    def test_live_class(self):
        call=next(c for row in self.stage.values() for c in row['dispatch'] if c[2])
        call[2]=None
        self.reject('runtime owner')

    def test_fixture(self):
        self.old['params']={}
        self.reject('fixture')

    def test_type(self):
        self.events['190'][3]=True
        self.reject('challenge count')

    def test_swapped_trace(self):
        r=next(x for x in self.stage.values() if any(not c[0].startswith('<') for c in x['dispatch']))
        r['dispatch'].append(next(c for c in r['dispatch'] if not c[0].startswith('<')))
        self.reject('registered entries')

    def test_missing_id(self):
        self.stage.popitem()
        self.reject('selection')


if __name__=='__main__':
    probe=Path(sys.argv.pop(1))
    unittest.main()
