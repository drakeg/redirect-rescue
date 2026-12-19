import unittest
from redirect_rescue.exports import Mapping, export
from redirect_rescue.inventory import Destination

class ExportsTests(unittest.TestCase):
    def setUp(self):
        self.inventory=[Destination('https://example.test/new'), Destination('https://example.test/a'), Destination('https://example.test/b'), Destination('https://example.test/evil%20path')]
    def run_export(self, rows, fmt='csv'):
        return export(rows,self.inventory,{'example.test'},fmt)
    def test_approved_only(self):
        result=self.run_export([Mapping('/old','https://example.test/new',True), Mapping('/skip','https://example.test/new')])
        self.assertIn('/old,https://example.test/new,301',result)
        self.assertNotIn('/skip',result)
    def test_formats(self):
        rows=[Mapping('/old.html','https://example.test/new',True)]
        self.assertIn(r'^/old\.html$',self.run_export(rows,'apache'))
        self.assertIn('QSD',self.run_export(rows,'apache'))
        self.assertIn('location = /old.html { return 301 https://example.test/new; }',self.run_export(rows,'nginx'))
    def test_conflicts_and_chains(self):
        cases=[[Mapping('/old','https://example.test/a',True),Mapping('/old','https://example.test/b',True)],
               [Mapping('/a','https://example.test/b',True),Mapping('/b','https://example.test/new',True)],
               [Mapping('/a','https://example.test/a',True)],
               [Mapping('/a','https://example.test/b',True),Mapping('/b','https://example.test/a',True)]]
        for rows in cases:
            with self.assertRaises(ValueError): self.run_export(rows)
    def test_injection_and_unapproved_inventory(self):
        for source in ['/a?x=1','/a%20b','/a;','/a\n','//a','/a/../b']:
            with self.assertRaises(ValueError): self.run_export([Mapping(source,'https://example.test/new',True)])
        for dest in ['https://evil.test/new','https://example.test/evil%20path']:
            with self.assertRaises(ValueError): self.run_export([Mapping('/old',dest,True)])
    def test_duplicate_identical(self):
        m=Mapping('/old','https://example.test/new',True)
        self.assertEqual(self.run_export([m,m]).count('/old'),1)
