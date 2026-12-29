"""Send a reviewed briefing to a specified Telegram chat."""
import argparse
import json
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from app.connections import load_local_env


class DeliveryError(Exception):
    pass


def format_briefing(markdown: str) -> str:
    lines = []
    for line in markdown.splitlines():
        line = line.strip()
        if line.startswith('#'):
            line = line.lstrip('#').strip()
        elif line.startswith('- '):
            line = '• ' + line[2:]
        lines.append(line)
    return '\n'.join(lines).strip()


def send_message(token: str, chat_id: str, text: str) -> int:
    if not token or not chat_id or not text.strip():
        raise DeliveryError('Token, chat ID and message are required')
    if len(text.encode('utf-16-le')) // 2 > 4096:
        raise DeliveryError('Message exceeds Telegram’s 4096-character limit; shorten the briefing')
    data = json.dumps({'chat_id': chat_id, 'text': text,
                       'link_preview_options': {'is_disabled': True}}).encode('utf-8')
    request = Request(f'https://api.telegram.org/bot{token}/sendMessage', data=data,
                      headers={'Content-Type': 'application/json'}, method='POST')
    try:
        with urlopen(request, timeout=20) as response:
            result = json.load(response)
        if not result.get('ok'):
            raise DeliveryError('Telegram did not confirm delivery')
        return int(result['result']['message_id'])
    except HTTPError as exc:
        raise DeliveryError(f'Telegram returned HTTP {exc.code}') from exc
    except (URLError, TimeoutError, ValueError, KeyError) as exc:
        raise DeliveryError('Telegram delivery could not be confirmed') from exc


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('briefing', type=Path, help='Reviewed Markdown briefing')
    parser.add_argument('--chat-id', help='Recipient chat ID')
    parser.add_argument('--send', action='store_true', help='Approve sending this file to the specified chat')
    args = parser.parse_args()
    try:
        message = format_briefing(args.briefing.read_text(encoding='utf-8-sig'))
        if not args.send:
            print(message)
            print('\nPreview only. Use --send and --chat-id to deliver after review.')
            return 0
        if not args.chat_id:
            parser.error('--chat-id is required with --send')
        load_local_env()
        send_message(os.environ.get('TELEGRAM_BOT_TOKEN', ''), args.chat_id, message)
        print('Telegram confirmed delivery.')
        return 0
    except (OSError, DeliveryError) as exc:
        print(f'Delivery not completed: {exc}')
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
