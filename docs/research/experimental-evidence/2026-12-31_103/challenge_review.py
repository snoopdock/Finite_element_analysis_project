import json
import sys
import unittest
import zipfile
from pathlib import Path
from review103 import verify, HERE


class Mutations(unittest.TestCase):
    def setUp(self):
        with zipfile.ZipFile(archive) as z:
            self.data = json.loads(z.read('controls.json'))
        self.keys = set(self.data['rows'])
        self.positions = json.loads((HERE.parent/'2026-12-31_93/positions.json').read_bytes())
        self.rows = self.data['rows']
        self.token = next(self.rows[k] for k in sorted(self.keys) if len(self.positions.get(k,[]))>1)
        self.reason = next(self.rows[k] for k in self.keys if k.endswith('[mutation_false_exact_cap]'))

    def reject(self, label):
        with self.assertRaisesRegex(ValueError,label):
            verify(self.data,self.keys,self.positions)

    def test_population(self):
        self.rows.pop(next(iter(self.keys)))
        self.reject('selection')

    def test_false_for_zero(self):
        for run in (self.token['attempts'][0], self.token['attempts'][-1]):
            run['visits'][0] = False
        self.reject('baseline')

    def test_wrong_exception(self):
        self.token['attempts'][2]['reason']='TypeError'
        self.reject('challenges')

    def test_lost_later_visit(self):
        del self.token['attempts'][-2]
        self.reject('challenges')

    def test_wrong_reason(self):
        self.reason['attempts'][1]['reason']='B: terminal'
        self.reject('challenges')

    def test_common_receipt_drift(self):
        for run in (self.reason['attempts'][0], self.reason['attempts'][-1]):
            run['receipt'] = ['changed']
        self.reject('prior receipt')

    def test_restoration(self):
        self.token['attempts'][1]['restored']=0
        self.reject('challenges')

    def test_replay(self):
        self.token['attempts'][-1]['receipt']=[]
        self.reject('restoration')


if __name__=='__main__':
    archive = Path(sys.argv.pop(1))
    unittest.main()
