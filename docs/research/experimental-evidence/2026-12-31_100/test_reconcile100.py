import unittest
from reconcile100 import bind, classify, diagnostic, index, trace


class Occurrences(unittest.TestCase):
    def setUp(self):
        self.sites = {'1':dict(file='helper',blob='abc',line='7',expression='assert ok')}
        self.w = dict(nodeid='x-B]',report='94-B',predicate='assert ok')
        self.data = {'report94':{'x-E]':dict(B='x-B]',site=['helper','abc',7],expression='assert ok')}}

    def test_first_only(self):
        order = ['1'] * 3
        indices, _, key = bind(self.w,order,self.sites,self.data)
        self.assertEqual(key,'x-E]')
        self.assertEqual(classify(order,0,indices,'94-B'),'WGG')

    def test_no_e_transfer(self):
        self.w.update(report='94-E',nodeid='x-E]')
        indices, _, _ = bind(self.w,['1'],self.sites,self.data)
        self.assertEqual(classify(['1'],0,indices,'94-E'),'E')

    def test_wrong_owner(self):
        self.data['report94']['x-E]']['B'] = 'y-B]'
        with self.assertRaisesRegex(ValueError,'counterpart'):
            bind(self.w,['1'],self.sites,self.data)

    def test_blob_drift(self):
        self.sites['1']['blob'] = 'other'
        with self.assertRaisesRegex(ValueError,'probe source'):
            bind(self.w,['1'],self.sites,self.data)

    def test_duplicate_id(self):
        with self.assertRaisesRegex(ValueError,'duplicate'):
            index([self.w,self.w],'nodeid')

    def test_no_double_assignment(self):
        for targets in ([1,1],[0],[3]):
            with self.assertRaisesRegex(ValueError,'overlap'):
                classify(['1']*3,1,targets,'96')

    def test_lanes(self):
        self.w.update(report='97')
        self.sites['1'].update(file='tests/structural_organization/test_f2k5a_reference_qualification.py',line='345')
        data = {'report97':{'x-B]':{'route':'P/U'}}}
        for n in (1,3):
            with self.assertRaisesRegex(ValueError,'multiplicity'):
                bind(self.w,['1']*n,self.sites,data)
        indices, _, _ = bind(self.w,['1']*2,self.sites,data)
        self.assertEqual(classify(['1']*2,0,indices,'97'),'PU')

    def test_exception_context(self):
        self.w.update(report='92',predicate='exception identity')
        record = dict(historical={'site':['helper','one',7]},successor={'site':['helper','two',7]})
        with self.assertRaisesRegex(ValueError,'exception context'):
            bind(self.w,['1'],self.sites,{'decisions':{'x-B]':record}})

    def test_receipt_is_not_a_pass(self):
        self.w.update(report='92',predicate='explicit absent effect rejection')
        self.assertEqual(bind(self.w,['1'],self.sites,{'decisions':{'x-B]':{}}})[0],[])

    def test_entry_not_a_pass(self):
        row = dict(events=[['helper',7,'entered'],['helper',7,'pass','ok']],calls=[['a','case',2]])
        doc = dict(rows={'a::case':row},sources={'helper':dict(blob='abc',sites={'7':'assert ok'})})
        args = doc,'a::case',{('helper','abc',7):'1'},self.sites
        self.assertEqual(trace(*args,['1'])[0],[1])
        with self.assertRaisesRegex(ValueError,'ordered passes'):
            trace(*args,['1','1'])
        row['calls'][0][1] = 'wrong'
        with self.assertRaisesRegex(ValueError,'entry'):
            trace(*args,['1'])

    def test_preserve_alias_pattern_and_source(self):
        a = 'fn at 0x123 is fn at 0x123'
        b = 'fn at 0xabc is fn at 0xabc'
        self.assertEqual(diagnostic(a,'1'),diagnostic(b,'1'))
        self.assertNotEqual(diagnostic(a,'1'),diagnostic('fn at 0xabc is fn at 0xdef','1'))
        self.assertNotEqual(diagnostic('return False','253'),diagnostic('return 0','253'))
