from datetime import datetime, timezone
import unittest
from unittest.mock import patch

from app.jobs.daily_telegram import main, telegram_digest
from app.notifications.telegram import DeliveryError


class DailyTelegramTests(unittest.TestCase):
    def test_digest_includes_links_and_wat(self):
        results = [{'status': 'ok', 'articles': [dict(source='Punch', title='Test news',
                    url='https://example.com/news', published_at='2026-12-29T07:00:00+00:00')]}]
        text = telegram_digest(results, datetime(2026, 12, 29, 7, tzinfo=timezone.utc))
        self.assertIn('29 December 2026', text)
        self.assertIn('https://example.com/news', text)
        self.assertIn('Internal preview', text)

    def test_empty_collection_not_sent(self):
        with self.assertRaises(DeliveryError):
            telegram_digest([], datetime.now(timezone.utc))

    @patch('app.jobs.daily_telegram.send_message')
    @patch('app.jobs.daily_telegram.collect_enabled')
    @patch('app.jobs.daily_telegram.load_local_env')
    @patch.dict('os.environ', {}, clear=True)
    @patch('sys.argv', ['daily_telegram', '--send'])
    def test_missing_configuration_never_sends(self, load, collect, send):
        self.assertEqual(main(), 1)
        collect.assert_not_called()
        send.assert_not_called()
