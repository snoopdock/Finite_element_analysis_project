"""Adversarial checks on evidence interpretation, separate from runtime injection."""
from copy import deepcopy
import unittest

from review90 import fault_check, outcome, receipt, validate_pending


class EvidenceTests(unittest.TestCase):
    def test_exact_tokens_on_both_sides(self):
        for integer,boolean in [(0,False),(1,True)]:
            candidates=[['engine','a',[[integer,'b']]]]
            pending=[[integer,'a','b',1]]
            validate_pending(candidates,pending,1)
            for value in (boolean,float(integer),None,-1):
                with self.assertRaises(ValueError):
                    validate_pending(candidates,[[value,'a','b',1]],1)
                with self.assertRaises(ValueError):
                    validate_pending([['engine','a',[[value,'b']]]],pending,1)

    def test_repeated_neighbor_and_stop(self):
        candidates=[['engine','a',[[0,'b'],[1,'b']]]]
        effects=[[0,'a','b',1],[1,'a','b',1]]
        validate_pending(candidates,effects[:1],1)
        for altered in [effects[::-1],effects[:1],effects[:1]*2]:
            with self.assertRaises(ValueError):
                validate_pending(candidates,altered,2)
        with self.assertRaises(ValueError):
            validate_pending([],[],0)
        validate_pending([['engine','a',[]]],[],0)

    def test_trust_and_payload(self):
        key='test.py::case[label]'
        old=dict(receipts=[['f2k6_label',dict(historical_property='prop',
            production_receipt=dict(variant_id='old',effects=[0,1]))]])
        sample=dict(receipts=[['prop',dict(variant_id='new',effects=[0,1])],
                              ['binding_at_call',[['walk','Engine',True]]]])
        self.assertEqual(receipt(key,old,sample),('B',1))
        for mode in ('binding','property','bool','variant'):
            changed=deepcopy(sample)
            payload,bindings=changed['receipts']
            if mode=='binding':
                bindings[1][0][2]=1
            if mode=='property':
                payload[0]='other'
            if mode=='bool':
                payload[1]['effects'][0]=False
            if mode=='variant':
                payload[1]['variant_id']='old'
            with self.assertRaises(ValueError):
                receipt(key,old,changed)

    def test_off_target_rejection(self):
        baseline=dict(params={},receipts=[['pending_probe',dict(pending=[[0,'a','b',1]])]])
        row=dict(params={},outcomes=dict(call='failed',setup='passed',teardown='passed'),
                 receipts=[['pending_probe',dict(pending=[[False,'a','b',1]],
                 injected=[['a',0,False]],invalid=[0])]],failure='AssertionError: unrelated')
        with self.assertRaises(ValueError):
            fault_check('strict',row,baseline)
        row['failure']='AssertionError: S190: non-integer pending occurrence'
        self.assertEqual(fault_check('strict',row,baseline),'strict rejection')
        row['receipts'][0][1]['pending'][0][0]=0
        with self.assertRaises(ValueError):
            fault_check('strict',row,baseline)

    def test_phase_failure_is_not_probe_evidence(self):
        for phase in ('setup','teardown'):
            row=dict(outcomes=dict(setup='passed',call='failed',teardown='passed'))
            row['outcomes'][phase]='failed'
            with self.assertRaises(ValueError):
                outcome(row,False)
