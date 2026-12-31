"""Mutation tests for the S1.92 adjudication boundary."""
from copy import deepcopy
import unittest
from adjudicate import asymmetric, original_boundary, phases, same, review89, verified


class DecisionChecks(unittest.TestCase):
    def setUp(self):
        self.key='test.py::original[same text]'
        self.doc=dict(rows={self.key:dict(params=dict(version=1),events=[
            ['helper.py',10,'pass','ok'],['helper.py',11,'pass','ok']])},
            sources={'helper.py':dict(blob='first')})

    def test_substitute_parameter_id(self):
        bad=deepcopy(self.doc)
        bad['rows']['test.py::substitute[same text]']=bad['rows'].pop(self.key)
        with self.assertRaises(KeyError):
            review89.compare(self.doc,bad,self.key,'e54')

    def test_helper_omitted(self):
        bad=deepcopy(self.doc)
        bad['rows'][self.key]['events'].pop()
        with self.assertRaises(ValueError):
            review89.compare(self.doc,bad,self.key,'e54')

    def test_same_test_new_blob(self):
        bad=deepcopy(self.doc)
        bad['sources']['helper.py']['blob']='second'
        with self.assertRaises(ValueError):
            review89.compare(self.doc,bad,self.key,'e54')

    def test_swapped_occurrences(self):
        with self.assertRaises(ValueError):
            same([[0,'a','b',1],[1,'a','b',1]],[[1,'a','b',1],[0,'a','b',1]],'alias positions')

    def test_boolean_tokens(self):
        for a,b in [(False,0),(True,1)]:
            with self.assertRaises(ValueError):
                same([a],[b],'token')

    def test_misleading_current_pass(self):
        row=dict(outcomes=dict(setup='passed',call='passed',teardown='passed'))
        with self.assertRaises(ValueError):
            original_boundary(self.key,row,row,{})

    def test_fixture_version(self):
        bad=deepcopy(self.doc)
        bad['rows'][self.key]['params']['version']=2
        with self.assertRaises(ValueError):
            review89.compare(self.doc,bad,self.key,'e54')

    def test_comparison_site_and_lane(self):
        single=dict(stops=[['test_u_reapply_comparative_controls',251]],
                    emissions=[['baseline','case',[0]],['actual','case',[False]]])
        both=dict(stops=[],emissions=[['baseline','case',[False]],['actual','case',[False]]])
        asymmetric(single,both)
        for key,value in [('stops',[]),('emissions',both['emissions']),
                          ('emissions',single['emissions'][::-1])]:
            with self.assertRaises(ValueError):
                asymmetric(dict(single,**{key:value}),both)
        with self.assertRaises(ValueError):
            asymmetric(single,dict(both,emissions=single['emissions']))

    def test_no_setup_credit(self):
        with self.assertRaises(ValueError):
            phases(dict(outcomes=dict(setup='failed',call='failed',teardown='passed')),False)

    def test_reject_ledger_edit(self):
        with self.assertRaises(ValueError):
            verified({'rows':{},'credit':1},'0'*64)
