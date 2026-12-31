from unittest import TestCase
from source99 import ast, Compare, obligation, replace, projection_cases, check, csv, Path, sha, json

HERE=Path(__file__).parent


class Controls(TestCase):
    def test_repeated_anchor(self):
        self.assertRaises(ValueError,replace,'same same','same','new')

    def test_missing_anchor(self):
        self.assertRaises(ValueError,replace,'none','same','new')

    def test_changed_comparator(self):
        self.assertRaises(ValueError,projection_cases,'def projection_equal(a,b): return a==b')

    def test_wrong_projection_arity(self):
        self.assertRaises(ValueError,Compare('other').visit,ast.parse('not projection_equal(a)'))

    def test_projection_direction(self):
        expr=ast.parse('not projection_equal(record.metadata, edge.metadata)')
        after=Compare('NetworkXGraphTraversalEngine._candidate_edges').visit(expr)
        self.assertEqual(ast.unparse(after),'edge.metadata != record.metadata')

    def test_wrong_provider(self):
        tree=ast.parse('def provider():\n    wrong = f()\n    return _binding_admit(self, current, rows)')
        self.assertRaises(ValueError,Compare('walk').visit,tree)

    def test_e_pair(self):
        row=dict(nodeid='x::test_qualified_prior_control_on_actual_variant[case-E]',epoch='e46',report='94-E',
                 source_stop='frozen adjacency rewrite',wrapper='INSUFFICIENT_EVIDENCE',credit='0')
        self.assertEqual(obligation(row)[2],'x::test_qualified_prior_control_on_actual_variant[case-B]')
        self.assertRaises(ValueError,obligation,dict(row,epoch='e54'))
        self.assertRaises(ValueError,obligation,dict(row,credit='1'))

    def test_wrong_group(self):
        row=dict(nodeid='x::test_actual_focused_control[a]',epoch='e54',source_stop='frozen producer rewrite',
                 wrapper='INSUFFICIENT_EVIDENCE',credit='0')
        self.assertRaises(ValueError,obligation,row)

    def test_provider_partition(self):
        for label,text in [('association_storage','builder isolation only'),('untagged_tuple','untagged provider only')]:
            row=dict(nodeid='x::test_u_reapply_comparative_controls['+label+']',epoch='e54',
                     source_stop='frozen producer rewrite',wrapper='INSUFFICIENT_EVIDENCE',credit='0')
            self.assertEqual(obligation(row)[1],text)

    def test_crosswalk(self):
        summary=json.loads((HERE/'summary99.json').read_bytes())
        path=HERE/'obligations.csv'
        self.assertEqual(sha(path.read_bytes()),summary['links_sha256'])
        with path.open() as stream:
            rows=list(csv.DictReader(stream))
        owners={r['review_id'] for r in rows}
        self.assertEqual(len(owners),274)
        self.assertEqual(len({r['nodeid'] for r in rows}),336)
        self.assertTrue(owners<={r['nodeid'] for r in rows})
        self.assertTrue(all(r['credit']=='0' and r['wrapper']=='INSUFFICIENT_EVIDENCE' for r in rows))
        self.assertEqual(sum(r['review_id']!=r['nodeid'] for r in rows),62)
