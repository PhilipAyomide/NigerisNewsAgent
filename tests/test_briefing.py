from datetime import datetime, timezone
import unittest

from app.briefing import canonical_url, group_reports, render_briefing


def article(source, title, url, time='2026-12-29T07:00:00+00:00'):
    return dict(source=source, title=title, url=url, published_at=time)


class BriefingTests(unittest.TestCase):
    def test_tracking_parameters_and_grouping(self):
        a = article('Punch', 'A report', 'https://example.com/story?utm_source=rss')
        b = article('Other', 'A report!', 'https://other.example/story')
        self.assertEqual(canonical_url(a['url']), 'https://example.com/story')
        groups = group_reports([dict(status='ok', articles=[a, b])])
        self.assertEqual(len(groups), 1)
        self.assertEqual(len(groups[0]), 2)

    def test_wat_and_failures_visible(self):
        results = [dict(source='Punch', status='ok', articles=[article('Punch', 'News', 'https://example.com')]),
                   dict(source='Other', status='failed', error='Feed returned HTTP 403')]
        text = render_briefing(results, datetime(2026, 12, 29, 7, tzinfo=timezone.utc))
        self.assertIn('08:00 WAT', text)
        self.assertIn('HTTP 403', text)
        self.assertIn('have not been verified', text)

    def test_empty_briefing(self):
        text = render_briefing([], datetime(2026, 12, 29, tzinfo=timezone.utc))
        self.assertIn('No recent reports', text)
