import unittest
from redirect_rescue.inventory import import_inventory, rank
class InventoryTests(unittest.TestCase):
    def test_csv_preserves_distinctions(self):
        data=b'url,title\nhttps://example.test/A,One\nhttps://example.test/A/,Two\nhttps://example.test/%41?q=x,Three\n'
        self.assertEqual(len(import_inventory(data,'csv',{'example.test'})),3)
    def test_xml_and_ranking(self):
        data=b'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://example.test/new/widget-123</loc></url><url><loc>https://example.test/new/widget-456</loc></url><url><loc>https://example.test/</loc></url></urlset>'
        result=rank('/old/widget-123',import_inventory(data,'xml',{'example.test'}))
        self.assertEqual(result[0]['url'],'https://example.test/new/widget-123')
        self.assertEqual(len(result),2)
        self.assertTrue(result[0]['reasons'])
    def test_reject(self):
        for url in ('https://evil.test/a','https://user@example.test/a','https://example.test/a#b'):
            with self.assertRaises(ValueError): import_inventory(('url\n'+url).encode(),'csv',{'example.test'})
        with self.assertRaises(ValueError): import_inventory(b'url\nhttps://example.test/a','csv',{'example.test'},max_rows=0)
    def test_no_homepage(self):
        d=import_inventory(b'url\nhttps://example.test/','csv',{'example.test'})
        self.assertEqual(rank('/missing',d,threshold=0),[])
