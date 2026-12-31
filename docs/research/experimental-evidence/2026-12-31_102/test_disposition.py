import unittest
from disposition import load, rebuild


class TestDisposition(unittest.TestCase):
    def setUp(self):
        self.tables = load()
        self.h, self.s, self.x, self.sites, self.r = self.tables

    def reject(self, reason):
        with self.assertRaisesRegex(ValueError, reason):
            rebuild(*self.tables)

    def test_order_independent(self):
        result = rebuild(*self.tables)
        self.r.reverse()
        self.assertEqual(result, rebuild(*self.tables))

    def test_duplicate(self):
        self.s[1] = self.s[0]
        self.reject('population')

    def test_swap(self):
        self.x[0]['review_id'], self.x[2]['review_id'] = self.x[2]['review_id'], self.x[0]['review_id']
        self.reject('pair')

    def test_fixture(self):
        self.s[0]['fixture'] = 'other'
        self.reject('source')

    def test_order(self):
        row = self.x[0]
        row['site_order'] = ' '.join(reversed(row['site_order'].split()))
        self.reject('order')

    def test_false_transfer(self):
        next(y for y in self.r if not y['caught'])['route_sha256'] = self.r[0]['route_sha256']
        self.reject('E transfer')

    def test_lost_escape(self):
        next(y for y in self.r if y['caught']=='[2]')['caught']='[]'
        self.reject('reason')

    def test_false_rejection(self):
        next(y for y in self.r if y['missing']=='incidental')['missing']='explicit'
        self.reject('token')

    def test_aggregate(self):
        self.sites[0]['G']='1'
        self.reject('site totals')

    def test_credit(self):
        self.r[0]['credit']='1'
        self.reject('credit')
