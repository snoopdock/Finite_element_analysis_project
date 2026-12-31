from unittest import TestCase
from review96 import classify, check_attempt, delta


class Controls(TestCase):
    def setUp(self):
        self.method='GraphTraversalEngine._candidate_edges'
        self.h=dict(producers=[[t,self.method] for t in ('6b2-legacy','6b2d2a-U')],
                    hits=[['P',None,1],['U',None,2]])
        self.m=dict(producers=[['legacy',self.method]],hits=[['M',None,1]])
        self.counts={'<f2k5d:'+t+':GraphTraversalEngine:_candidate_edges>':1
                     for t in ('6b2-legacy','6b2d2a-U')}
        self.assertEqual(self.scope(),'legacy')
        self.r=dict(params={'label':'cap_2'},restored=True,
            outcomes=dict(call='failed',setup='passed',teardown='passed'),passes=['P'],
            rejections=[['U',269]],hits=[['P',[2,3],1],['U',[2,3],2]],
            failure='assert examined == cap',receipts=[],producers=[])
        self.check()

    def scope(self):
        return classify('cap_2','legacy/U',self.h,self.m,self.counts)

    def check(self):
        check_attempt(self.r,['P','U'],'U',269,{'label':'cap_2'},[2,3])

    def test_nested_frame_counted(self):
        self.h['producers'].append(self.h['producers'][0])
        self.assertRaises(ValueError,self.scope)

    def test_missing_measured_call(self):
        self.m['producers'].clear()
        self.assertRaises(ValueError,self.scope)

    def test_order(self):
        self.h['producers'].reverse()
        self.assertRaises(ValueError,self.scope)

    def test_false_trust(self):
        self.m['producers'][0][0]='trusted'
        self.assertRaises(ValueError,self.scope)

    def test_builder_cannot_claim_producer(self):
        self.assertRaises(ValueError,classify,'association_storage','builder/provider only',self.h,self.m,self.counts)

    def test_empty_scopes(self):
        for label,expected in [('association_storage','builder'),('untagged_list','untagged')]:
            self.assertEqual(classify(label,'builder/provider only',
                dict(producers=[],hits=[['P',[],0],['U',[],0]]),
                dict(producers=[],hits=[['M',[],0]]),{}),expected)

    def test_rejected_before_u(self):
        self.r['passes']=[]
        self.assertRaises(ValueError,self.check)

    def test_wrong_assertion(self):
        self.r['rejections'][0][1]+=1
        self.assertRaises(ValueError,self.check)

    def test_wrong_id(self):
        self.r['params']['label']='cap_3'
        self.assertRaises(ValueError,self.check)

    def test_unrestored(self):
        self.r['restored']=False
        self.assertRaises(ValueError,self.check)

    def test_misleading_success(self):
        self.r['outcomes']['call']='passed'
        self.assertRaises(ValueError,self.check)

    def test_bool_position(self):
        self.assertRaises(ValueError,delta,443,[[False,1],[1,0]])

    def test_same_position(self):
        self.assertRaises(ValueError,delta,443,[[0,1],[0,1]])
