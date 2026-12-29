from datetime import datetime, timezone
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from app.collectors.rss import FeedError, collect_feed, parse_feed

NOW = datetime(2026, 12, 29, 12, tzinfo=timezone.utc)


def feed(items):
    return ('<rss version="2.0"><channel>' + ''.join(items) + '</channel></rss>').encode()


def item(title, url, date):
    return f'<item><title>{title}</title><link>{url}</link><pubDate>{date}</pubDate></item>'


class RssTests(unittest.TestCase):
    def test_recent_sorted_limited_and_deduplicated(self):
        data = feed([
            item('Older', 'https://example.com/old', 'Mon, 28 Dec 2026 10:00:00 GMT'),
            item('First', 'https://example.com/1', 'Tue, 29 Dec 2026 10:00:00 GMT'),
            item('Duplicate', 'https://example.com/1#section', 'Tue, 29 Dec 2026 09:00:00 GMT'),
            item('Second', 'https://example.com/2', 'Tue, 29 Dec 2026 08:00:00 GMT'),
            item('Future', 'https://example.com/3', 'Tue, 29 Dec 2026 13:00:00 GMT'),
        ])
        result = parse_feed(data, 'Example', now=NOW)
        self.assertEqual([a.title for a in result], ['First', 'Second'])
        self.assertEqual(result[0].published_at, '2026-12-29T10:00:00+00:00')

    def test_invalid_items_skipped(self):
        data = feed([item('Bad date', 'https://example.com', 'unknown'),
                     item('Bad URL', 'relative', 'Tue, 29 Dec 2026 10:00:00 GMT')])
        self.assertEqual(parse_feed(data, 'Example', now=NOW), [])

    def test_invalid_feed_reported(self):
        with self.assertRaises(FeedError):
            parse_feed(b'<html>', 'Example', now=NOW)

    @patch('app.collectors.rss.urlopen', side_effect=HTTPError('https://example.com', 403, 'Forbidden', {}, None))
    def test_http_failure_reported(self, _):
        with self.assertRaisesRegex(FeedError, 'HTTP 403'):
            collect_feed('https://example.com', 'Example')
