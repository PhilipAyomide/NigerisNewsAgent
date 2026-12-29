import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import MagicMock, patch

from app.notifications.telegram_chats import main


class ChatListTests(unittest.TestCase):
    @patch('app.notifications.telegram_chats.load_local_env')
    @patch.dict('os.environ', {'TELEGRAM_BOT_TOKEN': 'sample'})
    @patch('app.notifications.telegram_chats.urlopen')
    def test_lists_only_private_ids(self, open_url, _):
        response = MagicMock()
        response.read.return_value = b'{"ok":true,"result":[{"message":{"chat":{"type":"private","id":123},"text":"private text"}},{"message":{"chat":{"type":"group","id":456}}}]}'
        open_url.return_value.__enter__.return_value = response
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(main(), 0)
        self.assertIn('123', output.getvalue())
        self.assertNotIn('456', output.getvalue())
        self.assertNotIn('private text', output.getvalue())
