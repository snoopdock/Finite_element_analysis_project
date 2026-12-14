#!/usr/bin/env python3
"""Synthetic product and lasso controls; no native verdict claims."""
import unittest
import base64
from collections import defaultdict
from inspect_modern_ltl import guard_mask, accepting_lasso, evaluate_lasso, check_graph_word, lift_word, compare_product, check_source_asts, inspect_formula

class ProductControls(unittest.TestCase):
    def test_negative_raw_edge_census_not_occurrence_id(self):
        # A single recorded edge with occurrence ID 42 is still ONE edge.
        enc=lambda s:base64.b64encode(s.encode()).decode()
        fid='fixture';f='F hasLeader';p='0:0'
        r=defaultdict(list,{
            'LTL_FORMULA':[[fid,enc(f),'20261214']],
            'LTL_AST':[[fid,enc('EVENTUALLY(P[hasLeader])'),enc('NOT(EVENTUALLY(P[hasLeader]))')]],
            'P_ROOT':[[fid,p]],'B_NODE':[[fid,'0','true']],
            'B_EDGE':[[fid,'0','0','85',enc('-/[!hasLeader]')]],
            'P_NODE':[[fid,p,'false','0','true','1']],
            'P_EDGE':[[fid,p,p,'42']],
            'P_CENSUS':[[fid,'1','0','1','1','1','true','false']],
            'EXPAND':[[fid,p,'1','0','1']],
            'LTL_RUN':[[fid,'RETURNED']],
            'LTL_RESULT':[[fid,'false','1','1','true',enc('violation')]],
            'LASSO':[[fid,'cycle','0','42']]})
        gs={'0':(None,None,None,(0,0,0))}
        trans={'42':['42','0','0','forward','false','BINARY']}
        result=inspect_formula(fid,f,['F','hasLeader'],False,r,{'0':'fixture'},gs,trans,'0',set())
        self.assertEqual(result['disposition'],'QUALIFIED_NEGATIVE')
        self.assertEqual(result['native_product']['raw_edges'],1)
    def test_native_concatenated_guard_34(self):
        self.assertEqual(guard_mask('-/[!hasMsghasLeader]'),34)
    def test_native_concatenated_guard_17(self):
        self.assertEqual(guard_mask('-/[!hasMsg!hasLeader]'),17)
    def test_concatenated_all_three(self):
        self.assertEqual(guard_mask('-/[hasLeader!hasMsgtwoLeaders]'),32)
    def test_concatenated_unknown_suffix(self):
        with self.assertRaisesRegex(ValueError,'unsupported guard literal sequence'):guard_mask('-/[hasLeaderunknown]')
    def test_mixed_delimiter_rejected(self):
        with self.assertRaisesRegex(ValueError,'unsupported guard literal sequence'):guard_mask('-/[hasLeader,!hasMsgtwoLeaders]')
    def test_empty_literal_rejected(self):
        with self.assertRaisesRegex(ValueError,'unsupported guard literal sequence'):guard_mask('-/[hasLeader,]')
    def test_double_negation_rejected(self):
        with self.assertRaisesRegex(ValueError,'unsupported guard literal sequence'):guard_mask('-/[!!hasLeader]')
    def test_public_negation_ast(self):
        check_source_asts('EVENTUALLY(P[hasLeader])','NOT(EVENTUALLY(P[hasLeader]))')
    def test_reject_wrong_negation_ast(self):
        with self.assertRaisesRegex(ValueError,'negated source AST mismatch'):
            check_source_asts('EVENTUALLY(P[hasLeader])','NOT(ALWAYS(P[hasLeader]))')
    def test_reject_empty_source_ast(self):
        with self.assertRaisesRegex(ValueError,'negated source AST mismatch'):
            check_source_asts('','NOT()')
    def test_guard_true(self):
        self.assertEqual(guard_mask('-/[]'),255)
    def test_guard_conjunction(self):
        self.assertEqual(guard_mask('-/[hasLeader,!hasMsg]'),(1<<1)|(1<<5))
    def test_guard_unknown(self):
        with self.assertRaisesRegex(ValueError,'unsupported guard literal sequence'):guard_mask('-/[unknown]')
    def test_accepting_self_loop(self):
        w,n,a=accepting_lasso('a',{'a':[('a','1')]},{'a'})
        self.assertEqual((w,n,a),({'prefix':[],'cycle':[('a','a','1')]},1,1))
    def test_accepting_acyclic(self):
        self.assertIsNone(accepting_lasso('a',{'a':[('b','1')],'b':[('b','2')]},{'a'})[0])
    def test_unreachable_acceptance(self):
        self.assertIsNone(accepting_lasso('a',{'a':[('a','1')],'b':[('b','2')]},{'b'})[0])
    def test_nontrivial_accepting_cycle(self):
        w,_,a=accepting_lasso('a',{'a':[('b','1')],'b':[('c','2')],'c':[('b','3')]},{'c'})
        self.assertEqual(a,1);self.assertEqual(w['prefix'][-1][1],'c');self.assertEqual(w['cycle'][-1][1],'c')
    def test_source_word_temporal_evaluation(self):
        self.assertFalse(evaluate_lasso(['F','hasLeader'],[0,0],1))
        self.assertTrue(evaluate_lasso(['G',['F','hasLeader']],[0,1],1))
        self.assertFalse(evaluate_lasso(['G',['or','hasMsg',['X','hasMsg']]],[2,0],1))
    def tiny(self):
        gs={'0':(None,None,None,(0,0,0)),'1':(None,None,None,(1,0,0))}
        trans={'1':['1','0','1','leader','false','BINARY'],'2':['2','1','1','hasLeader','true','FLAG']}
        return gs,trans,{'1'}
    def test_terminal_completion(self):
        gs,t,d=self.tiny()
        self.assertEqual(check_graph_word(['1'],[],'0',t,d,gs,['G',['not','hasLeader']]),(['C'],False))
    def test_reject_empty_cycle_nonfinal(self):
        gs,t,d=self.tiny()
        with self.assertRaisesRegex(ValueError,'empty cycle not at final'):check_graph_word([],[],'0',t,d,gs,['F','hasLeader'])
    def test_reject_flag_as_progress(self):
        gs,t,d=self.tiny()
        with self.assertRaisesRegex(ValueError,'native cycle occurrence'):check_graph_word(['1'],['2'],'0',t,d,gs,['F','hasLeader'])
    def test_reject_disconnected_prefix(self):
        gs,t,d=self.tiny()
        with self.assertRaisesRegex(ValueError,'native prefix occurrence'):check_graph_word(['2'],[],'0',t,d,gs,['F','hasLeader'])
    def test_lift_requires_acceptance(self):
        o={'0:0':[('1:0','1')],'1:0':[('1:0','C')]}
        self.assertIsNotNone(lift_word('0:0',o,['1'],['C'],{'1:0'}))
        self.assertIsNone(lift_word('0:0',o,['1'],['C'],{'0:0'}))
    def test_lift_requires_exact_occurrence(self):
        o={'0:0':[('1:0','1')],'1:0':[('1:0','C')]}
        self.assertIsNone(lift_word('0:0',o,['999'],['C'],{'1:0'}))
    def test_full_product_distinct_occurrences(self):
        gs,t,d=self.tiny();t['3']=['3','0','1','leader','false','BINARY']
        root,n,out,accept=compare_product('0','0',{'0':True},[('0','0',255,'-/[]')],gs,t,d)
        self.assertEqual(n,{'0:0','1:0'});self.assertEqual(out['0:0'],[('1:0','1'),('1:0','3')])
        self.assertEqual(out['1:0'],[('1:0','C')]);self.assertEqual(accept,n)
    def test_disabled_guard(self):
        gs,t,d=self.tiny()
        _,n,out,_=compare_product('0','0',{'0':True},[('0','0',guard_mask('-/[hasLeader]'),'-/[hasLeader]')],gs,t,d)
        self.assertEqual(n,{'0:0'});self.assertEqual(out['0:0'],[])

if __name__=='__main__':unittest.main(verbosity=2)
