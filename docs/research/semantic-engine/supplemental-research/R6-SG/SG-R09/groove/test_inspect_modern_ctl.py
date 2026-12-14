#!/usr/bin/env python3
"""Focused synthetic integrity controls, not native results."""
import base64, unittest
from collections import defaultdict
from inspect_modern_ctl import compare_marker, check_facade, exact_set
def enc(s):return base64.b64encode(s.encode()).decode()
def marker():
    return ['A_RAW','B01-raw',enc('false -> false'),enc('IMPLIES(FALSE,FALSE)'),enc('IMPLIES(FALSE,FALSE)'),'2','true']
class Controls(unittest.TestCase):
    def test_exact_set(self):
        self.assertTrue(exact_set(['a','b'],{'a','b'},'test')['match'])
    def test_equal_count_wrong_set(self):
        self.assertEqual(exact_set(['a','c'],{'a','b'},'test'),{'match':False,'missing':['b'],'extra':['c']})
    def test_duplicate_satisfaction(self):
        with self.assertRaisesRegex(ValueError,'duplicate state'):exact_set(['a','a'],{'a','b'},'test')
    def test_raw_operator(self):
        r=marker();r[4]=enc('OR(FALSE,FALSE)')
        with self.assertRaisesRegex(ValueError,'raw Boolean operator'):compare_marker(r,['0','1'],{'0':'a','1':'b'},'0','false -> false',{'a','b'},'IMPLIES(FALSE,FALSE)')
    def test_marker_correct(self):
        self.assertTrue(compare_marker(marker(),['0','1'],{'0':'a','1':'b'},'0','false -> false',{'a','b'},'IMPLIES(FALSE,FALSE)')['match'])
    def test_root_membership(self):
        r=marker();r[-1]='false'
        with self.assertRaisesRegex(ValueError,'cardinality/root'):compare_marker(r,['0','1'],{'0':'a','1':'b'},'0','false -> false',{'a','b'})
    def test_foreign_state(self):
        with self.assertRaisesRegex(ValueError,'foreign SAT'):compare_marker(marker(),['0','9'],{'0':'a','1':'b'},'0','false -> false',{'a','b'})
    def fixture(self):
        rows=defaultdict(list)
        rows['FACADE']=[['A_RAW','nl.utwente.groove.verify.CTLModelFacade$GTSFacade','0','2'],['T','ModernCtl$Totalized','0','2']]
        for route in ['A_RAW','T']:
            rows['F_NODE'] += [[route,'0','0'],[route,'1','1']]
            rows['F_PROP'].append([route,'1',enc('final')])
            rows['F_EDGE'].append([route,'1','0','1','BINARY',enc('create-msg')])
            rows['F_EDGE'].append([route,'2','1','1','FLAG',enc('hasLeader')])
        rows['F_EDGE'].append(['T','C-1','1','1','BINARY',enc('deadlock-completion')])
        return rows,{'0','1'},{'1':['1','0','1','create-msg','false','BINARY'],'2':['2','1','1','hasLeader','true','FLAG']},'0',{'1'}
    def test_facades(self):
        self.assertEqual(check_facade(*self.fixture())['T']['completion'],1)
    def test_missing_completion(self):
        args=self.fixture();args[0]['F_EDGE'].pop()
        with self.assertRaisesRegex(ValueError,'edge coverage'):check_facade(*args)
    def test_flag_not_progress(self):
        args=self.fixture();args[0]['F_EDGE'][1][4]='BINARY'
        with self.assertRaisesRegex(ValueError,'incidence/role'):check_facade(*args)
    def test_completion_role(self):
        args=self.fixture();args[0]['F_EDGE'][-1][4]='FLAG'
        with self.assertRaisesRegex(ValueError,'completion domain/role'):check_facade(*args)
    def test_changed_observation(self):
        args=self.fixture();args[0]['F_PROP'][1][-1]=enc('open')
        with self.assertRaisesRegex(ValueError,'changed native nodes/observations'):check_facade(*args)
    def test_changed_edge_prop(self):
        args=self.fixture();args[0]['F_EDGE'][3][-1]=enc('twoLeaders')
        with self.assertRaisesRegex(ValueError,'changed native edge proposition'):check_facade(*args)

if __name__=='__main__':unittest.main(verbosity=2)
