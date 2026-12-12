# Created and owned by Shoukhin.
import unittest,json,copy,tempfile
from pathlib import Path
from core import run
E=json.loads(Path(__file__).with_name("example.json").read_text())
class Tests(unittest.TestCase):
    def test_partition(self):
        r=run(E)["ranges"];self.assertEqual(r,[dict(start=0,end=2047),dict(start=2048,end=4095)])
    def test_odd(self):
        r=run(dict(E,expected_bytes=5,workers=3))["ranges"];self.assertEqual(r,[dict(start=0,end=0),dict(start=1,end=2),dict(start=3,end=4)])
    def test_http_denied(self):
        self.assertRaises(ValueError,run,dict(E,url="http://example.test/sample.bin"))
    def test_digest_required(self):
        self.assertRaises(ValueError,run,dict(E,sha256="bad"))
    def test_limit(self):
        self.assertRaises(ValueError,run,dict(E,expected_bytes=70000000))
    def test_verified_assembly(self):
        import hashlib
        from core import download
        data=b"sample-data";d=dict(E,expected_bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),workers=3)
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"new.bin";r=download(d,p,fetch=lambda endpoint,n,a,b,ctx:data[a:b+1]);self.assertTrue(r["verified"]);self.assertEqual(p.read_bytes(),data);self.assertRaises(ValueError,download,d,p,fetch=lambda *args:b"")
    def test_wrong_digest(self):
        from core import download
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"new.bin";self.assertRaises(ValueError,download,E,p,fetch=lambda endpoint,n,a,b,ctx:b"x"*(b-a+1));self.assertFalse(p.exists())
    def test_short_range(self):
        from core import download
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"new.bin";self.assertRaises(ValueError,download,E,p,fetch=lambda *args:b"");self.assertFalse(p.exists())
