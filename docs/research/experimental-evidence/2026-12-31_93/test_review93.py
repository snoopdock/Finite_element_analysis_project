from unittest import TestCase
from guard import OccurrenceTokenError, require_occurrence
from review93 import check


class Controls(TestCase):
    def test_exact_type(self):
        class Int(int):
            pass
        for token in (False,True,Int(1),0.0,'0'):
            with self.assertRaisesRegex(OccurrenceTokenError,'non-integer'):
                require_occurrence(token,int(token))

    def test_missing_before_index(self):
        with self.assertRaisesRegex(OccurrenceTokenError,'missing'):
            require_occurrence(None,0)

    def test_positions(self):
        for i in (0,1,3):
            self.assertEqual(require_occurrence(i,i),i)
            with self.assertRaisesRegex(OccurrenceTokenError,'wrong position'):
                require_occurrence(i+1,i)
        for oracle in (False,-1,None):
            with self.assertRaisesRegex(ValueError,'invalid occurrence oracle'):
                require_occurrence(0,oracle)

    def setUp(self):
        self.expected=[[0,'a','b',1]]
        self.baseline=dict(params=[0],receipts=[['x',0]])
        self.row=dict(self.baseline,outcomes=dict(setup='passed',call='passed',teardown='passed'))
        def reads(token):
            return [[token,'a','b',1,'TokenCapture.installed.<locals>.effect',12]]
        self.row['attempts']=[
            dict(target='P',reads=dict(P=reads(False),U=[]),restored=1,reason='non-integer'),
            dict(target='U',reads=dict(P=reads(0),U=reads(False)),restored=1,reason='non-integer'),
            dict(target=None,reads=dict(P=reads(0),U=reads(0)),restored=0)]
        self.validate()

    def validate(self):
        check(self.row,self.expected,['P','U'],'boolean',self.baseline)

    def test_missing_lane(self):
        self.row['attempts'].pop(1)
        self.assertRaises(AssertionError,self.validate)

    def test_common_error(self):
        for reads in self.row['attempts'][-1]['reads'].values():
            reads[0][0]=False
        self.assertRaises(AssertionError,self.validate)

    def test_incidental_error(self):
        self.row['attempts'][0]['reason']='TypeError'
        self.assertRaises(AssertionError,self.validate)

    def test_no_restore(self):
        self.row['attempts'][1]['restored']=0
        self.assertRaises(AssertionError,self.validate)

    def test_skipped_replay(self):
        self.row['attempts'].pop()
        self.assertRaises(AssertionError,self.validate)

    def test_receipt_type_drift(self):
        self.row['receipts']=[['x',False]]
        self.assertRaises(AssertionError,self.validate)
