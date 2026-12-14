#!/usr/bin/env python3
"""Synthetic evidence parser and exact frozen-reference admission tests."""
import base64
import unittest
from collections import defaultdict
import compare_native as c

def enc(s):return base64.b64encode(str(s).encode()).decode()
def record(*p):return '\t'.join(map(str,p))
def state_records():
    s='0'
    rows=[record('S',s,'true','true','true','false','false','false','false',0,1,enc('prime'),enc('actual'),enc('[]'),enc('[]'),1,'false')]
    for i in range(1,5):
        rows.append(record('N',s,'v'+str(i),'VALUE',enc('int'),enc(i),'true',enc('v'+str(i))))
        rows.append(record('N',s,'p'+str(i),'OBJECT',enc('Proc'),'-','true',enc('p'+str(i))))
    rows.append(record('N',s,'c','OBJECT',enc('Counter'),'-','true',enc('c')))
    def e(a,r,l,b):return record('E',s,a,r,enc(l),b)
    rows.append(e('c','BINARY','count','v4'))
    for i in range(1,5):
        rows.extend([e('p'+str(i),'BINARY','nr','v'+str(i)),e('p'+str(i),'FLAG','follower','p'+str(i)),e('p'+str(i),'BINARY','next','p'+str(i%4+1))])
    rows.extend([record('TYPECHECK',s,'true',enc('[]'))]+[record('Q',s,p,0) for p in sorted(c.PROPS)]+[record('D',s,'del-proc',4,0),record('D',s,'discard2',0,0)])
    return rows
# Deliberately artificial one-state relation: tests evidence plumbing, not native semantics.
REF={'states':[{'key':'0,0,0,0,0','properties':{p:False for p in c.PROPS}}],'arcs':[]}
def log(rows):
    return '\n'.join([record('BEGIN_EXPORT',0,1,0,0,1,'true')]+rows+[record('END_EXPORT',1,0,0,1,'true'),record('G02.3C_NATIVE_CLOSED',1,0,0,1)])+'\n'

class EvidenceTests(unittest.TestCase):
    def test_exact_frozen_relation(self):
        r=c.load_reference(c.HERE/'historical-strict-dangling-reference-relation.json')
        self.assertEqual(len(r['states']),240)
        self.assertEqual(len(r['arcs']),806)
    def test_complete_synthetic_export(self):
        r=c.compare(log(state_records()),REF)
        self.assertTrue(r['native_closed_export'])
        self.assertTrue(r['projected_relation_agrees'])
    def test_incomplete_export_rejected(self):
        with self.assertRaisesRegex(ValueError,'closure'):
            c.compare(log(state_records()).split('G02.3C_NATIVE_CLOSED')[0],REF)
    def test_extra_value_not_silently_discarded(self):
        r=c.compare(log(state_records()+[record('N',0,'v5','VALUE',enc('int'),enc(5),'true',enc('v5'))]),REF)
        self.assertFalse(r['projected_relation_agrees'])
        self.assertIn('0',r['invalid_projections'])
    def test_missing_edge_not_silently_discarded(self):
        rows=state_records()
        rows.remove(record('E',0,'p4','BINARY',enc('next'),'p1'))
        self.assertFalse(c.compare(log(rows),REF)['projected_relation_agrees'])
    def test_same_size_wrong_relation(self):
        ref={'states':REF['states'],'arcs':[{'source':'0,0,0,0,0','rule':'leader','message':1,'target':'0,0,0,0,0'}]}
        self.assertFalse(c.compare(log(state_records()),ref)['projected_relation_agrees'])
    def test_property_observation_mismatch(self):
        rows=state_records()
        rows[rows.index(record('Q',0,'hasMsg',0))]=record('Q',0,'hasMsg',1)
        self.assertFalse(c.compare(log(rows),REF)['projected_relation_agrees'])

if __name__=='__main__':unittest.main(verbosity=2)
