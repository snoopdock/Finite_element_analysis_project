#!/usr/bin/env python3
"""Synthetic schema/closure controls, not simulated GROOVE correctness tests."""
import unittest
from inspect_modern_bfs import verify, TRANS, PROPS


def fixture():
    # Two retained graphs, one direct proof, two transitions (one property),
    # and different local node/edge numbers in each graph. Values deliberately
    # use opaque labels: this verifier checks scopes, not semantic projection.
    lines=[]
    def add(*v): lines.append('\t'.join(map(str,v)))
    add('STOP','false','false',0,0,0,2,2,2,2,'opaque',1)
    add('BFS_BEGIN',0,2,2)
    for s in (0,1):
        add('DISCOVER',s+1,s)
        add('S',s,'true','true','true','false','false','false','false','false',0,0,'opaque','opaque','opaque','opaque',0,'false')
        for n in sorted(TRANS):add('C',s,n,int(s==0 and n=='create-msg'))
        for n in sorted(PROPS):add('Q',s,n,int(s==1 and n=='hasMsg'))
        for n in ('del-proc','discard2'):add('D',s,n,0,0)
    def graph(scope,i,a,b,e):
        add('GRAPH',scope,i,2,1,'true','opaque')
        add('N',scope,i,a,'OBJECT','opaque','-','true','-')
        add('N',scope,i,b,'VALUE','opaque','opaque','true','opaque')
        add('E',scope,i,e,a,'BINARY','label',b)
    graph('state',0,10,11,100)
    graph('state',1,20,21,200)
    graph('proof-target',1,30,31,300)
    # A unique newly created object in the direct target is the Msg.
    lines[lines.index('N\tproof-target\t1\t30\tOBJECT\topaque\t-\ttrue\t-')]='N\tproof-target\t1\t30\tOBJECT\tTXNn\t-\ttrue\t-'
    add('P',1,0,'create-msg')
    add('EVENT',1,0,1,'create-msg','BINARY')
    add('EVENT',2,1,1,'hasMsg','FLAG')
    add('T',1,0,1,'create-msg','false','BINARY','true','false','false','false','opaque','opaque')
    add('T',2,1,1,'hasMsg','true','FLAG','true','false','false','false','opaque','opaque')
    def pattern(scope,i,kind,a,b,e):
        add('MAP',scope,i,kind,'true',2,1)
        add('MN',scope,i,kind,0,a,'opaque')
        add('MN',scope,i,kind,1,b,'opaque')
        add('ME',scope,i,kind,0,0,'label',1,e,a,'label',b)
    pattern('proof',1,'pattern',10,11,100)
    pattern('property','1-hasMsg-0','pattern',20,21,200)
    pattern('transition',1,'anchor',10,11,100)
    pattern('transition',1,'proof',10,11,100)
    pattern('transition',2,'anchor',20,21,200)
    # Explicitly absent optional transition proof map is not fabricated.
    add('MAP','transition',2,'proof','false',0,0)
    def morph(scope,i,a,b,e,c,d,f):
        add('MORPH',scope,i,2,1)
        add('HN',scope,i,a,c);add('HN',scope,i,b,d)
        add('HE',scope,i,e,a,'label',b,f,c,'label',d)
    morph('proof',1,10,11,100,30,31,300)
    morph('transition',1,10,11,100,20,21,200)
    morph('transition',2,20,21,200,20,21,200)
    add('COMATCH','proof',1,1)
    add('CN','proof',1,0,'[30]')
    add('COMATCH_RECONSTRUCTION','proof',1,0,30)
    add('BFS_END',2,2,2,1,0,0)
    add('G03.3.3_NATIVE_CLOSED',2,2,1)
    return '\n'.join(lines)+'\n'


def guard_fixture():
    s=fixture().replace('C\t0\tcreate-msg\t1','C\t0\tcreate-msg\t0').replace('C\t0\tforward\t0','C\t0\tforward\t1')
    s=s.replace('P\t1\t0\tcreate-msg','P\t1\t0\tforward').replace('EVENT\t1\t0\t1\tcreate-msg','EVENT\t1\t0\t1\tforward').replace('T\t1\t0\t1\tcreate-msg','T\t1\t0\t1\tforward')
    s=s.replace('COMATCH_RECONSTRUCTION\tproof\t1\t0\t30\n','')
    for scope,kind in [('proof','pattern'),('transition','proof')]:
        prefix=f'{scope}\t1\t{kind}'
        s=s.replace(f'MAP\t{prefix}\ttrue\t2\t1\n',f'MAP\t{prefix}\ttrue\t3\t1\n')
        s+=f'MN\t{prefix}\t6\t99\tYm9vbA==\nMV\t{prefix}\t6\t99\tYm9vbA==\tdHJ1ZQ==\ttrue\tdHJ1ZQ==\tdHJ1ZQ==\n'
    return s


class IntegrityTests(unittest.TestCase):
    def test_complete(self):
        r=verify(fixture())
        self.assertEqual(r['states'],2)
        self.assertEqual(r['gts_transitions'],2)
        self.assertEqual(r['direct_applications'],1)
        self.assertEqual(r['structured_maps'],6)
        self.assertEqual(r['creator_reconstructions'],1)
        self.assertEqual(r['missing_transition_proof_maps'],1)
        self.assertEqual(r['property_truth_states']['hasMsg'],1)

    def rejected(self, old, new, expected):
        s=fixture()
        self.assertIn(old,s)
        with self.assertRaisesRegex(ValueError,expected):
            verify(s.replace(old,new,1))

    def test_open_state(self):
        self.rejected('STOP\tfalse\tfalse\t0\t0','STOP\tfalse\tfalse\t1\t1','incomplete exploration')

    def test_missing_listener_event(self):
        self.rejected('EVENT\t2\t1\t1\thasMsg\tFLAG\n','','listener transition count')

    def test_invalid_graph_endpoint(self):
        self.rejected('E\tstate\t0\t100\t10\tBINARY\tlabel\t11','E\tstate\t0\t100\t10\tBINARY\tlabel\t99','edge inventory')

    def test_wrong_pattern_scope(self):
        self.rejected('MN\tproof\t1\tpattern\t0\t10','MN\tproof\t1\tpattern\t0\t20','node image scope')

    def test_wrong_morphism_scope(self):
        self.rejected('HN\tproof\t1\t10\t30','HN\tproof\t1\t10\t20','morphism node scope')

    def test_wrong_comatch_scope(self):
        self.rejected('CN\tproof\t1\t0\t[30]','CN\tproof\t1\t0\t[20]','comatch node scope')

    def test_wrong_proof_count(self):
        self.rejected('C\t0\tcreate-msg\t1','C\t0\tcreate-msg\t2','proof count')

    def test_missing_map(self):
        self.rejected('MAP\ttransition\t2\tproof\tfalse\t0\t0\n','','map coverage')

    def test_missing_creator_reconstruction(self):
        self.rejected('COMATCH_RECONSTRUCTION\tproof\t1\t0\t30\n','','creator reconstruction coverage')

    def test_wrong_creator_image(self):
        self.rejected('COMATCH_RECONSTRUCTION\tproof\t1\t0\t30','COMATCH_RECONSTRUCTION\tproof\t1\t0\t31','created Msg identity')

    def test_wrong_creator_key(self):
        self.rejected('COMATCH_RECONSTRUCTION\tproof\t1\t0\t30','COMATCH_RECONSTRUCTION\tproof\t1\t9\t30','creator comatch reconstruction image')

    def test_algebraic_guard(self):
        self.assertEqual(verify(guard_fixture())['algebraic_guard_images'],2)

    def test_missing_guard_evidence(self):
        s=guard_fixture(); row=next(l for l in s.splitlines() if l.startswith('MV\tproof\t'))
        with self.assertRaisesRegex(ValueError,'node image scope'):
            verify(s.replace(row+'\n','',1))

    def test_false_guard(self):
        s=guard_fixture().replace('Ym9vbA==\tdHJ1ZQ==\ttrue','Ym9vbA==\tZmFsc2U=\ttrue',1)
        with self.assertRaisesRegex(ValueError,'guard value evidence'):
            verify(s)

    def test_wrong_guard_identity(self):
        s=guard_fixture().replace('MV\tproof\t1\tpattern\t6\t99','MV\tproof\t1\tpattern\t6\t98',1)
        with self.assertRaisesRegex(ValueError,'guard value evidence'):
            verify(s)

    def test_extraneous_guard(self):
        s=guard_fixture()+'MV\tproof\t1\tpattern\t7\t99\tYm9vbA==\tdHJ1ZQ==\ttrue\tdHJ1ZQ==\tdHJ1ZQ==\n'
        with self.assertRaisesRegex(ValueError,'unused or mis-scoped guard evidence'):
            verify(s)

    def test_guard_key_removed(self):
        s=guard_fixture().replace('MAP\tproof\t1\tpattern\ttrue\t3\t1','MAP\tproof\t1\tpattern\ttrue\t2\t1').replace('MN\tproof\t1\tpattern\t6\t99\tYm9vbA==\n','')
        with self.assertRaisesRegex(ValueError,'guard rule node coverage'):
            verify(s)

    def test_unreachable_state(self):
        s=fixture().replace('EVENT\t1\t0\t1\tcreate-msg','EVENT\t1\t0\t0\tcreate-msg').replace('T\t1\t0\t1\tcreate-msg','T\t1\t0\t0\tcreate-msg')
        with self.assertRaisesRegex(ValueError,'unreachable retained state'):
            verify(s)


if __name__=='__main__':
    unittest.main(verbosity=2)
