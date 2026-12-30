import unittest
from producer import compare_pair, producer_receipt
from qualify import encode, sha


class ProducerTests(unittest.TestCase):
    def test_digest_binds_metadata(self):
        p = dict(architecture='P', baseline_commit='a', baseline_report_sha256='0', effects=[1])
        old = dict(candidate='U', U_procedure_receipt_equal=True, observations=dict(effects=[1]),
                   live_P_receipt_sha256=sha(encode(p).encode()))
        receipt = [['f2k6b2_P_case',p]]
        producer_receipt('case',old,receipt)
        with self.assertRaises(ValueError):
            producer_receipt('other',old,receipt)
        p['baseline_commit']='b'
        with self.assertRaises(ValueError):
            producer_receipt('case',old,receipt)
        p['baseline_commit']='a'
        old['observations']['effects']=[True]
        with self.assertRaises(ValueError):
            producer_receipt('case',old,receipt)

    def test_same_neighbor_different_occurrence(self):
        pair = dict(clean=dict(batches=[['a',[[0,'b'],[1,'b']]]],
                               effects=[[0,'a','b',1],[1,'a','b',1]], examined=2,stop=None))
        old = dict(candidate_tokens=[['a',[0,1]]],effect_tokens=[[0,'a','b',1],[1,'a','b',1]],
                   checked=dict(examined=2,stop=None))
        compare_pair(old,pair)
        old['effect_tokens'].reverse()
        with self.assertRaises(ValueError):
            compare_pair(old,pair)
