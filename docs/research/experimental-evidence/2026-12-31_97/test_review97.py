from unittest import TestCase
from review97 import attempt, mutation, SPEC, IG


class Controls(TestCase):
    def setUp(self):
        self.batch=[['candidates','a',[]]]
        self.params={'label':'isolated'}
        self.row=dict(params=self.params,target='U',missing=[],restored=False,
            outcomes=dict(setup='passed',call='failed',teardown='passed'),passed=['P'],
            reads=[['P',self.batch,self.batch,0,0,0,None],['U',self.batch,[],0,0,0,None]],
            stop=[['U',SPEC,345,'AssertionError']],receipts=[],
            failure='AssertionError: B: ordered candidate/effect events')
        self.check()

    def check(self):
        attempt(self.row,['P','U'],'U','first',[self.batch,0,0,0,None],{'label':'isolated'})

    def test_absent_batch_is_not_an_empty_batch(self):
        self.assertRaises(ValueError,mutation,[],0,'first')

    def test_extra_effect(self):
        self.assertEqual(mutation(self.batch,0,'second'),self.batch+[['effect',0,'unexpected']])

    def test_no_change(self):
        self.row['reads'][1][2]=self.batch
        self.assertRaises(ValueError,self.check)

    def test_omitted_p(self):
        self.row['passed']=[]
        self.assertRaises(ValueError,self.check)

    def test_false_zero(self):
        self.row['reads'][0][3]=False
        self.assertRaises(ValueError,self.check)

    def test_token_type(self):
        self.assertRaises(ValueError,mutation,[['effect',False,'edge']],1,'first')

    def test_reordered_result(self):
        self.row['reads'].reverse()
        self.assertRaises(ValueError,self.check)

    def test_wrong_fixture(self):
        self.row['params']={'label':'empty_selector'}
        self.assertRaises(ValueError,self.check)

    def test_incidental_indexing(self):
        events=[['candidates','a',[[0,'b']]],['effect',0,'edge']]
        r=dict(self.row,target='M',reads=[],passed=[],missing=['M',0,None],restored=True,
               stop=[['M',IG,264,'TypeError']],
               failure='TypeError: list indices must be integers or slices, not NoneType')
        def verify():
            attempt(r,['M'],'M','second',[events,1,1,1,None],self.params)
        verify()
        r['restored']=False
        self.assertRaises(ValueError,verify)
        r['restored']=True
        r['stop'][0][-1]='OccurrenceTokenError'
        self.assertRaises(ValueError,verify)

    def test_misleading_success(self):
        self.row['outcomes']['call']='passed'
        self.assertRaises(ValueError,self.check)

    def test_wrong_assertion(self):
        self.row['stop'][0][2]+=1
        self.assertRaises(ValueError,self.check)
