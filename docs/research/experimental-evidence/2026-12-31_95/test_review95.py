from copy import deepcopy
from unittest import TestCase
from review95 import json, sample, sha
from plan95 import target


class Controls(TestCase):
    def setUp(self):
        label='control_admission_networkx_invalid'
        path,line,name,key=target(label)
        self.key='entry.py::test_actual_focused_control['+label+']'
        params=dict(label=label,procedure='test',args=['networkx',1])
        self.entry=dict(entry_blob='entry',fixture_sha=sha(json.dumps(params,sort_keys=True).encode()),procedure='test')
        sources={'entry.py':dict(blob='entry'),path:dict(blob='helper',sites={str(line):'assert counter == 1'})}
        self.docs=[]
        for fail in (False,True):
            row=dict(params=params,events=[[path,line-1,'pass','prior']],
                     outcomes=dict(setup='passed',call='failed' if fail else 'passed',teardown='passed'),
                     hit=[path,line,name,key,[1,2],fail],receipts=[])
            if fail:
                row.update(failure='assert counter == 1',rejected=[[path,line]])
            else:
                row['events'].append([path,line,'pass','target'])
            self.docs.append(deepcopy(dict(mode='e54',sources=sources,rows={self.key:row})))
        self.bad=self.docs[1]['rows'][self.key]
        self.check()

    def check(self):
        return sample(*self.docs,self.key,self.entry)

    def test_wrong_id(self):
        other=self.key.replace('networkx','scipy')
        for doc in self.docs:
            doc['rows'][other]=doc['rows'].pop(self.key)
        self.key=other
        self.assertRaises(ValueError,self.check)

    def test_changed_fixture(self):
        self.bad['params']['args'][1]=True
        self.assertRaises(ValueError,self.check)

    def test_missing_helper(self):
        self.bad['events'].clear()
        self.assertRaises(ValueError,self.check)

    def test_wrong_blob(self):
        self.docs[1]['sources'][self.bad['hit'][0]]['blob']='other'
        self.assertRaises(ValueError,self.check)

    def test_wrong_rejection(self):
        self.bad['rejected'][0][1]+=1
        self.assertRaises(ValueError,self.check)

    def test_unexpected_pass(self):
        self.bad['outcomes']['call']='passed'
        self.assertRaises(ValueError,self.check)

    def test_same_wrong_counter(self):
        for d in self.docs:
            d['rows'][self.key]['hit'][4][0]=True
        self.assertRaises(ValueError,self.check)

    def test_no_change(self):
        for d in self.docs:
            d['rows'][self.key]['hit'][4][1]=1
        self.assertRaises(ValueError,self.check)

    def test_nan_tag_cannot_impersonate_a_float(self):
        new='entry.py::test_actual_focused_control[depth_nan]'
        for d in self.docs:
            d['rows'][new]=d['rows'].pop(self.key)
            d['rows'][new]['params'].update(label='depth_nan',
                args=['tuple',[['tuple',['nan',{'nonfinite_float':'NaN'}]]]])
        self.key=new
        with self.assertRaisesRegex(ValueError,'raw NaN'):
            self.check()

    def test_dropped_rejection(self):
        self.bad.pop('rejected')
        self.assertRaises(ValueError,self.check)

    def test_unexpected_emission(self):
        self.bad['receipts'].append(['misleading',True])
        self.assertRaises(ValueError,self.check)
