import json
import unittest
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError

from app.notifications.telegram import DeliveryError, format_briefing, send_message


class TelegramDeliveryTests(unittest.TestCase):
    def test_format(self):
        self.assertEqual(format_briefing('# Briefing\n\n- Punch'), 'Briefing\n\n• Punch')

    @patch('app.notifications.telegram.urlopen')
    def test_send(self, open_url):
        response = MagicMock()
        response.read.return_value = b'{"ok":true,"result":{"message_id":42}}'
        open_url.return_value.__enter__.return_value = response
        self.assertEqual(send_message('test-token', '123', 'Hello'), 42)
        payload = json.loads(open_url.call_args.args[0].data)
        self.assertEqual(payload['chat_id'], '123')
        self.assertEqual(payload['text'], 'Hello')

    @patch('app.notifications.telegram.urlopen', side_effect=HTTPError('https://example.com', 400, 'Bad request', {}, None))
    def test_failure(self, _):
        with self.assertRaisesRegex(DeliveryError, 'HTTP 400'):
            send_message('test-token', '123', 'Hello')

    def test_long_message_not_sent(self):
        with self.assertRaisesRegex(DeliveryError, '4096'):
            send_message('test-token', '123', 'x' * 4097)
