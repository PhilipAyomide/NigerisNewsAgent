"""Optional connection checks for configured newsroom services."""
import json
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def load_local_env(path: Path = Path('.env')) -> None:
    """Read simple KEY=value lines without replacing process settings."""
    if not path.is_file():
        return
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        line = line.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        key, value = line.split('=', 1)
        key, value = key.strip(), value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
            value = value[1:-1]
        if key:
            os.environ.setdefault(key, value)


def check_supabase() -> str:
    url = os.environ.get('SUPABASE_URL', '').strip().rstrip('/')
    key = os.environ.get('SUPABASE_KEY', '').strip()
    if not url or not key:
        return 'Not configured'
    if not url.startswith('https://'):
        return 'Invalid project URL (HTTPS required)'
    request = Request(url + '/auth/v1/settings', headers={'apikey': key})
    try:
        with urlopen(request, timeout=15) as response:
            return f'Connected (HTTP {response.status})'
    except HTTPError as exc:
        return f'Failed (HTTP {exc.code})'
    except (URLError, TimeoutError, ValueError):
        return 'Failed (connection error)'


def check_telegram() -> str:
    token = os.environ.get('TELEGRAM_BOT_TOKEN', '').strip()
    if not token:
        return 'Not configured'
    try:
        with urlopen(f'https://api.telegram.org/bot{token}/getMe', timeout=15) as response:
            data = json.load(response)
        if data.get('ok'):
            return 'Connected'
        return 'Failed (Telegram response)'
    except HTTPError as exc:
        return f'Failed (HTTP {exc.code})'
    except (URLError, TimeoutError, ValueError):
        return 'Failed (connection or response error)'


if __name__ == '__main__':
    load_local_env()
    print('Supabase:', check_supabase())
    print('Telegram:', check_telegram())
