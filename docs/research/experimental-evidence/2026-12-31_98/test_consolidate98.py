"""Verify the published tables independently of the ZIP traversal."""
import csv
from collections import Counter
import json
from pathlib import Path
from unittest import TestCase
from consolidate98 import sha, wire, same, require, check_token, source_stop, HISTORICAL, OPEN, FAIL

HERE=Path(__file__).resolve().parent


def audit(rows,sites,summary):
    index={int(s['site']):s for s in sites}
    require(len(index)==len(sites)==351,'duplicate site')
    require(len({r['nodeid'] for r in rows})==len(rows)==336,'duplicate wrapper')
    counters={k:Counter() for k in ('frozen','measured','absent_ids','frozen_ids','measured_ids')}
    for r in rows:
        same([r['wrapper'],r['credit']],[OPEN,'0'],'credit')
        numbers=list(map(int,r['frozen_site_order'].split()))
        size=int(r['measured'])
        require(0<=size<len(numbers)==int(r['frozen']),'prefix size')
        same(size,int(r['common_site_prefix']),'common prefix')
        prefix=numbers[:size]
        missing=sorted(set(numbers)-set(prefix))
        same(missing,list(map(int,r['missing_site_ids'].split())),'missing IDs')
        same(len(missing),int(r['absent_sites']),'missing count')
        for label,seq in [('frozen',numbers),('measured',prefix)]:
            counters[label].update(seq)
            counters[label+'_ids'].update(set(seq))
            keys=[[index[i]['file'],index[i]['blob'],int(index[i]['line'])] for i in seq]
            same(sha(wire(keys).encode()),r[label+'_order'],'sequence digest')
        counters['absent_ids'].update(missing)
    for label,counts in counters.items():
        same([counts[n] for n in index],[int(v[label]) for v in index.values()],'site totals')
    adverse=sorted(r['nodeid'] for r in rows if r['unguarded_failure'])
    same(sha(json.dumps(adverse).encode()),summary['unguarded_ids'],'adverse IDs')
    same([len(adverse),sum(r['unguarded_failure']=='Boolean and missing' for r in rows)],[47,6],'overlap')


class Review(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary=json.loads((HERE/'summary98.json').read_bytes())
        for name,pin in cls.summary['files'].items():
            same(sha((HERE/name).read_bytes()),pin,'file hash')
        def table(name):
            with (HERE/name).open(encoding='utf-8',newline='') as stream:
                return list(csv.DictReader(stream))
        cls.rows,cls.sites=table('wrappers.csv'),table('sites.csv')

    def test_crosswalk(self):
        audit(self.rows,self.sites,self.summary)

    def changed(self,**changes):
        self.assertRaises(ValueError,audit,[dict(self.rows[0],**changes),*self.rows[1:]],self.sites,self.summary)

    def test_credit_transfer(self):
        self.changed(credit='1')

    def test_substituted_id(self):
        self.changed(nodeid=self.rows[1]['nodeid'])

    def test_missing_site_erased(self):
        self.changed(missing_site_ids='')

    def test_order(self):
        self.changed(frozen_site_order=' '.join(reversed(self.rows[0]['frozen_site_order'].split())))

    def test_helper_omitted(self):
        self.changed(frozen_site_order=self.rows[0]['frozen_site_order'].split(' ',1)[1])

    def test_blob_drift(self):
        self.assertRaises(ValueError,audit,self.rows,[dict(self.sites[0],blob='new'),*self.sites[1:]],self.summary)

    def test_adverse_id(self):
        row=next(r for r in self.rows if r['unguarded_failure'])
        rows=[dict(r,unguarded_failure='') if r is row else r for r in self.rows]
        self.assertRaises(ValueError,audit,rows,self.sites,self.summary)

    def test_spurious_pass(self):
        row=dict(outcomes=dict(setup='passed',call='passed',teardown='passed'))
        self.assertRaises(ValueError,source_stop,self.rows[0]['nodeid'],row,{})

    def test_guard_cannot_replace_historical_result(self):
        d={'token':dict(unguarded_exact_type=FAIL,frozen_common='accepted',
            frozen_asymmetric='rejected by P/U equality',missing='null index')}
        guard={'measured':{'boolean':{'single':['non-integer']},'missing':{'single':['missing']}}}
        same(check_token(d,guard,{'explicit_rejection':FAIL}),'Boolean and missing','dual finding')
        self.assertRaises(ValueError,check_token,d,guard,{'explicit_rejection':'CURRENT_EQUIVALENCE_VERIFIED'})
