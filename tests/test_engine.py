import unittest
from redirect_rescue.engine import analyze

def log(path,status=404,agent='Browser',day=1):
    return f'192.0.2.1 - user [{day:02}/Dec/2026:12:00:00 +0000] "GET {path} HTTP/1.1" {status} 42 "-" "{agent}"\n'

class EngineTests(unittest.TestCase):
    def test_counts_privacy(self):
        r=analyze([log('/Old?secret=abc',day=2),log('/Old',410,'Crawler'),log('/old'),log('/good',200),'bad'])
        self.assertEqual(r['observed_requests'],4)
        self.assertEqual(r['malformed_records'],1)
        self.assertEqual(r['broken']['/Old']['requests'],2)
        self.assertEqual(r['broken']['/Old']['bot_requests'],1)
        self.assertEqual(r['broken']['/Old']['first'].day,1)
        self.assertNotIn('secret',str(r)); self.assertNotIn('192.0.2.1',str(r))
        self.assertEqual(r['broken']['/Old']['statuses'],{404:1,410:1})
    def test_distinctions(self):
        self.assertEqual(len(analyze([log('/A'),log('/A/'),log('/%41')])['broken']),3)
    def test_limits(self):
        with self.assertRaises(ValueError): analyze([log('/a')],max_bytes=1)
        with self.assertRaises(ValueError): analyze([log('/a'),log('/b')],max_records=1)
    def test_invalid_target(self):
        self.assertEqual(analyze([log('//evil.test'),log('/a',999)])['malformed_records'],2)
