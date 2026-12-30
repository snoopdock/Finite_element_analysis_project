import unittest
from preserve import build, screen, sha, zipfile, io, tempfile, Path

def archive(name,content):
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w') as z:
        z.writestr(name,content)
    return buf.getvalue()

class Evidence(unittest.TestCase):
    def test_roundtrip(self):
        data=archive('code.py',b'@atexit.register')
        r=dict(artifact=1,sha256=sha(data),group='NX',bytes=len(data))
        with tempfile.TemporaryDirectory() as d:
            build([r],Path(d),lambda _:data)
            with zipfile.ZipFile(Path(d)/'NX.zip') as z:
                self.assertEqual(z.read('1.zip'),data)
            self.assertRaises(ValueError,build,[r,r],Path(d),lambda _:data)
        with tempfile.TemporaryDirectory() as d:
            self.assertRaises(ValueError,build,[dict(r,sha256='0'*64)],Path(d),lambda _:data)
    def test_rejections(self):
        for name,value in [('a.txt',b'x@example.com'),('a.log',b'ghp_'+b'a'*36),('../x.txt',b'x'),('a.bin',b'x'),('a.json',b'\0')]:
            with self.subTest(name=name):
                self.assertRaises(ValueError,screen,archive('nested.zip',archive(name,value)))
