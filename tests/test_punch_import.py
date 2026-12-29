import unittest

from app.collectors.punch_import import make_import
from app.collectors.rss import Article


class ImportTests(unittest.TestCase):
    def test_import_preserves_metadata_and_escapes_text(self):
        article = Article('Punch', "Lagos' update", 'https://example.com/1', '2026-12-29T10:00:00+00:00', ())
        sql = make_import([article])
        self.assertIn("'Lagos'' update'", sql)
        self.assertIn('on conflict (url) do update', sql)
        self.assertIn("s.name = 'Punch'", sql)

    def test_empty_or_other_source_rejected(self):
        with self.assertRaises(ValueError):
            make_import([])
        with self.assertRaises(ValueError):
            make_import([Article('Other', 'Title', 'https://example.com', '2026-12-29', ())])
