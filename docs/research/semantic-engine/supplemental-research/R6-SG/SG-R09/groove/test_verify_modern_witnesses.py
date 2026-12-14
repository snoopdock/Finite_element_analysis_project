#!/usr/bin/env python3
"""Corruption controls on in-memory copies of the qualified native log.
Never modify the original artifact. Exercise inner verifier, not archive pin.
"""
import os, unittest, zipfile
from pathlib import Path
from verify_modern_witnesses import verify

ARTIFACT=Path(os.environ.get('GROOVE_ARTIFACT','github-actions-artifact-16791064559.zip'))
class Overlay:
    def __init__(self,z,old,new):
        self.z=z;self.old=old;self.new=new
    def read(self,name):
        b=self.z.read(name)
        if name=='builtin-bfs.log':
            if b.count(self.old)!=1:raise AssertionError('ambiguous corruption target')
            return b.replace(self.old,self.new,1)
        return b

class WitnessControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z=zipfile.ZipFile(ARTIFACT)
        cls.lines=cls.z.read('builtin-bfs.log').splitlines()
    @classmethod
    def tearDownClass(cls):cls.z.close()
    def corrupt(self,prefix,edit,expected):
        old=next(l for l in self.lines if l.startswith(prefix));a=old.split(b'\t');new=edit(a)
        with self.assertRaisesRegex(ValueError,expected):verify(Overlay(self.z,old+b'\n',new+b'\n' if new else b''))
    def test_wrong_match_incidence(self):
        self.corrupt(b'ME\tproof\t1\tpattern\t',lambda a:b'\t'.join(a[:5]+[b'4']+a[6:]),'match edge incidence/label')
    def test_wrong_match_label(self):
        self.corrupt(b'ME\tproof\t1\tpattern\t',lambda a:b'\t'.join(a[:6]+[b'bmV4dA==']+a[7:]),'match edge incidence/label')
    def test_missing_surviving_edge(self):
        self.corrupt(b'HE\tproof\t1\t',lambda a:b'','morphism exact surviving domain/image')
    def test_wrong_morphism_image(self):
        self.corrupt(b'HN\tproof\t1\t',lambda a:b'\t'.join(a[:4]+[b'0']),'morphism (injectivity nodes|edge incidence/label/role|semantic identity)')
    def test_missing_creator_comatch(self):
        self.corrupt(b'CN\tproof\t1\t2\t',lambda a:b'','exact selected comatch')
    def test_wrong_property_representative(self):
        self.corrupt(b'MN\tproperty\t1-hasMsg-0\tpattern\t',lambda a:b'\t'.join(a[:5]+[b'0']+a[6:]),'node image type')
    def test_core_missing_action(self):
        self.corrupt(b'T\t1\t',lambda a:b'','native/direct occurrence correspondence')
    def test_core_invalid_algebra(self):
        self.corrupt(b'N\tstate\t0\t',lambda a:b'\t'.join(a[:7]+[b'false']+a[8:]),'node uniqueness/algebra')
    def test_anchor_not_restriction(self):
        # Swap a valid Proc anchor image to a different Proc in the same graph.
        self.corrupt(b'MN\ttransition\t1\tanchor\t1\t',lambda a:b'\t'.join(a[:5]+[b'5']+a[6:]),'anchor restriction')

if __name__=='__main__':unittest.main(verbosity=2)
