import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError, URLError

from app.connections import check_supabase, check_telegram, load_local_env


class ConnectionTests(unittest.TestCase):
    @patch.dict(os.environ, {}, clear=True)
    def test_unconfigured(self):
        self.assertEqual(check_supabase(), 'Not configured')
        self.assertEqual(check_telegram(), 'Not configured')

    @patch.dict(os.environ, {'SUPABASE_URL': 'https://example.com', 'SUPABASE_KEY': 'sample'}, clear=True)
    @patch('app.connections.urlopen')
    def test_supabase_success(self, open_url):
        open_url.return_value.__enter__.return_value.status = 200
        self.assertEqual(check_supabase(), 'Connected (HTTP 200)')
        self.assertEqual(open_url.call_args.args[0].full_url, 'https://example.com/auth/v1/settings')

    @patch.dict(os.environ, {'TELEGRAM_BOT_TOKEN': 'sample'}, clear=True)
    @patch('app.connections.urlopen')
    def test_telegram_success(self, open_url):
        response = MagicMock()
        response.read.return_value = b'{"ok":true}'
        open_url.return_value.__enter__.return_value = response
        self.assertEqual(check_telegram(), 'Connected')

    @patch.dict(os.environ, {'TELEGRAM_BOT_TOKEN': 'sample'}, clear=True)
    @patch('app.connections.urlopen', side_effect=URLError('offline'))
    def test_telegram_offline(self, _):
        self.assertEqual(check_telegram(), 'Failed (connection or response error)')

    @patch.dict(os.environ, {'SUPABASE_URL': 'https://example.com', 'SUPABASE_KEY': 'sample'}, clear=True)
    @patch('app.connections.urlopen', side_effect=HTTPError('https://example.com', 401, 'Unauthorized', {}, None))
    def test_supabase_error(self, _):
        self.assertEqual(check_supabase(), 'Failed (HTTP 401)')

    @patch.dict(os.environ, {'BRIEFING_HOUR': '9'}, clear=True)
    def test_local_settings(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / '.env'
            path.write_text('BRIEFING_HOUR=8\nNEWS_TIMEZONE=Africa/Lagos\n', encoding='utf-8')
            load_local_env(path)
            self.assertEqual(os.environ['BRIEFING_HOUR'], '9')
            self.assertEqual(os.environ['NEWS_TIMEZONE'], 'Africa/Lagos')
