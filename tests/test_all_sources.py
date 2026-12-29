import unittest
from unittest.mock import patch

from app.collectors.all_sources import collect_enabled
from app.collectors.rss import FeedError
from app.sources import SOURCES


class AllSourcesTests(unittest.TestCase):
    @patch('app.collectors.all_sources.collect_feed', side_effect=FeedError('Feed returned HTTP 403'))
    def test_failures_do_not_stop_other_sources(self, collect):
        results = collect_enabled()
        self.assertEqual(len(results), len(SOURCES))
        self.assertEqual(collect.call_count, sum(s.collection_enabled for s in SOURCES))
        self.assertEqual(sum(r['status'] == 'failed' for r in results), collect.call_count)
        self.assertEqual(sum(r['status'] == 'skipped' for r in results), 5)
