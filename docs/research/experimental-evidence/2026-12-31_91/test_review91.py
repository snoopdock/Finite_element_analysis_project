"""Negative controls for historical evidence, independent of production tests."""
from copy import deepcopy
import unittest
from review91 import P,U,PRODUCERS,alternative,mutant,pair,producer_lane,sha,wire


class Evidence(unittest.TestCase):
    def test_paired(self):
        payload={'reach':{'legacy':1}}
        raw=sha(wire(payload).encode())
        receipt=dict(live_P_receipt_sha256=raw,U_procedure_receipt_equal=True,observations=payload)
        row=dict(installations=[[m,'installed',PRODUCERS] for m in (P,U)],
                 pairs=[[role,'f2k6b2_P_case',raw,payload] for role in ('baseline','actual')])
        pair(row,receipt,'case')
        for change in ('order','lost','boolean','label','digest'):
            bad=deepcopy(row)
            if change=='order':
                bad['installations'].reverse()
            if change=='lost':
                bad['installations'][0][2]=PRODUCERS[:-1]
            if change=='boolean':
                bad['pairs'][1][3]={'reach':{'legacy':True}}
            if change=='label':
                bad['pairs'][1][1]='other'
            if change=='digest':
                bad['pairs'][0][2]='wrong'
            with self.assertRaises(ValueError):
                pair(bad,receipt,'case')

    def test_nonentry(self):
        self.assertEqual(producer_lane('untagged_copy',{}),'builder/provider only')
        with self.assertRaises(ValueError):
            producer_lane('native_networkx_diamond',{})
        with self.assertRaises(ValueError):
            producer_lane('container_append',{'<f2k5d:6b2-legacy:cls:name>':1})

    def test_architecture(self):
        def sample(arch):
            return dict(params=dict(architecture=arch,label='case'),receipts=[['key',
                dict(architecture=arch,variant_id=arch,reach=dict(state=1,driver_B=int(arch=='B')),
                     receipts=[1])]])
        b=sample('B')
        alternative(b,sample('E'),dict(route='inner'))
        for change in ('fixture','driver','order','source'):
            e=sample('E')
            payload=e['receipts'][0][1]
            if change=='fixture':
                e['params']['label']='different'
            if change=='driver':
                payload['reach']['driver_B']=1
            if change=='order':
                payload['receipts']=[True]
            if change=='source':
                payload['variant_id']='B'
            with self.assertRaises(ValueError):
                alternative(b,e,dict(route='inner'))

    def test_mutation(self):
        name='collapse_parallel'
        sample=dict(methods=['call'],case='A',reached=[[name]],actual_events=[0,1],
                    restored_equal=True,A=['accept'],B=['reject'],mutant_trusted=False)
        mutant(name,sample,sample)
        for key,value in [('actual_events',[1,0]),('restored_equal',1),('B',['accept']),('reached',[])]:
            with self.assertRaises(ValueError):
                mutant(name,sample,dict(sample,**{key:value}))
