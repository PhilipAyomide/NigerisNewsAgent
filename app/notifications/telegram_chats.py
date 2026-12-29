"""List private chat IDs visible in the bot's pending updates."""
import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

from app.connections import load_local_env


def main() -> int:
    load_local_env()
    token = os.environ.get('TELEGRAM_BOT_TOKEN', '')
    if not token:
        print('Telegram token is not configured.')
        return 1
    try:
        with urlopen(f'https://api.telegram.org/bot{token}/getUpdates', timeout=20) as response:
            result = json.load(response)
        if not result.get('ok'):
            print('Telegram did not return updates.')
            return 1
        ids = set()
        for update in result.get('result', []):
            chat = update.get('message', {}).get('chat', {})
            if chat.get('type') == 'private' and 'id' in chat:
                ids.add(chat['id'])
        if not ids:
            print('No pending private chats. Send /start to your bot, then retry.')
        else:
            print('Private chat IDs:', ', '.join(str(i) for i in sorted(ids)))
        return 0
    except HTTPError as exc:
        print(f'Telegram returned HTTP {exc.code}.')
    except (URLError, TimeoutError, ValueError):
        print('Could not retrieve Telegram updates.')
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
