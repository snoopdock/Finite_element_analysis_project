import copy
import unittest
from qualify import fault, same, paired, mutation


class EvidenceTests(unittest.TestCase):
    def test_typed_identity(self):
        for a,b in [(1,True), ('control-B','control-E'), (['helper','helper'],['helper']),
                    (['file', 'blob1', 42],['file','blob2',42]), (['fixture',1],['fixture',2]),
                    ({'wrapper':'failed'}, {'wrapper':'passed'})]:
            with self.assertRaises(ValueError):
                same(a,b)

    def test_fault_path(self):
        meta = dict(difference_paths=['/0/1/original_state/source'],
                    historical_frame='prototype', production_frame='kernel')
        old = [['case',dict(original_state=dict(source='prototype',hits=1))]]
        new = copy.deepcopy(old)
        new[0][1]['original_state']['source']='kernel'
        fault(old,new,meta)
        for key,value in [('hits',True),('source','other')]:
            changed=copy.deepcopy(new)
            changed[0][1]['original_state'][key]=value
            with self.assertRaises(ValueError):
                fault(old,changed,meta)

    def test_order_and_trust(self):
        def sample(t):
            return dict(trust=t,batches=[['v',[[0 if t else None,'x'],[1 if t else None,'y']]]],
                        effects=[[0 if t else None,'v','x',1],[1 if t else None,'v','y',1]],
                        examined=2,stop=None,delta={})
        row=dict(args=[],clean=sample(True),wrapped=sample(False),restored=True)
        self.assertEqual(paired(row,[]),2)
        for name in ['occurrence','swap','bool','restoration','stop','wrapped token']:
            change=copy.deepcopy(row)
            if name=='occurrence':
                change['clean']['effects'][0][0]=1
            elif name=='swap':
                change['wrapped']['effects'].reverse()
            elif name=='bool':
                change['clean']['effects'][0][0]=False
            elif name=='restoration':
                change['restored']=False
            elif name=='stop':
                change['wrapped']['stop']='limit'
            else:
                change['wrapped']['effects'][0][0]=0
            with self.assertRaises(ValueError):
                paired(change,[])

    def test_distance(self):
        def record(addr):
            return dict(A=['reject','A: distance\n<genexpr> at '+addr+'>'],B=['reject','order'],
                        actual_events=[1,2],case='fifo',reached=True,restored_equal=True)
        a,b = record('0x42'),record('0x43')
        mutation(a,b)
        b['actual_events'].reverse()
        with self.assertRaises(ValueError):
            mutation(a,b)
