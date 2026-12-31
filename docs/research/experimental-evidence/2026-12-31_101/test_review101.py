from copy import deepcopy
import unittest
from review101 import audit, classify, clean_receipt, projection, reasons, same


class Controls(unittest.TestCase):
    def setUp(self):
        calls = [['walk','engine',True,False],['drive']]
        visits = [['91',1,'capture'],['91',2,'capture']]
        baseline = dict(calls=calls,visits=visits,target=0,passed=['91','91'],rejected=[],
                        pass_indices=[1,2],reject_indices=[],injected=None,outcome='returned',restored=True)
        attempts = [baseline]
        for i in [1,2]:
            attempts.append(dict(calls=deepcopy(calls[:i]),visits=deepcopy(visits[:i]),target=i,
                                 passed=['91']*(i-1),rejected=['91'],pass_indices=list(range(1,i)),
                                 reject_indices=[i],injected='91',outcome='assertion',restored=True))
        attempts.append(deepcopy(baseline))
        self.r = dict(receipts=[0],replayed=[0],outcomes=dict(setup='passed',call='passed',
                      teardown='passed'),attempts=attempts)
        self.second = attempts[2]

    def test_later_visit(self):
        self.assertEqual(audit('k',self.r)[1],[])

    def test_caught_is_distinct(self):
        self.second['outcome'] = 'returned'
        self.assertEqual(audit('k',self.r)[1],[2])

    def test_lost_visit(self):
        self.r['attempts'].pop(2)
        with self.assertRaisesRegex(ValueError,'schedule'):
            audit('k',self.r)

    def test_prior_route(self):
        self.second['calls'].reverse()
        with self.assertRaisesRegex(ValueError,'route prefix'):
            audit('k',self.r)

    def test_earlier_rejection(self):
        self.second['reject_indices'] = [1]
        with self.assertRaisesRegex(ValueError,'exact rejection'):
            audit('k',self.r)

    def test_unrestored(self):
        self.second['restored'] = False
        with self.assertRaisesRegex(ValueError,'challenge'):
            audit('k',self.r)

    def test_boolean_is_not_zero(self):
        self.r['replayed'] = [False]
        with self.assertRaisesRegex(ValueError,'receipt replay'):
            audit('k',self.r)

    def test_policy_type(self):
        with self.assertRaisesRegex(ValueError,'policy'):
            classify({'calls':[['walk','engine',1,True]]})

    def test_probe_coverage(self):
        with self.assertRaisesRegex(ValueError,'native challenge'):
            projection([])

    def test_wrong_reason_population(self):
        with self.assertRaisesRegex(ValueError,'caught ids'):
            reasons({},[])

    def test_mask_only_known_generator(self):
        x = 'generator object check_math.<locals>.<genexpr> at 0x123>'
        y = x.replace('123','456')
        k = 'test[mutation_fifo_to_lifo]'
        self.assertEqual(clean_receipt(k,x),clean_receipt(k,y))
        self.assertNotEqual(clean_receipt(k,x),clean_receipt(k,y+' extra'))
        self.assertNotEqual(clean_receipt('other',x),clean_receipt('other',y))

    def test_exact_numeric_type(self):
        with self.assertRaises(ValueError):
            same(1,1.0,'coercion')
