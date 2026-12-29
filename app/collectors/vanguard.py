"""Vanguard collector preview. No archive writes or message delivery."""
from dataclasses import asdict
import json
import sys

from app.collectors.rss import collect_feed, FeedError

FEED_URL = 'https://www.vanguardngr.com/feed/'


def main() -> int:
    try:
        articles = collect_feed(FEED_URL, 'Vanguard')
    except FeedError as exc:
        print(f'Vanguard collection failed: {exc}', file=sys.stderr)
        return 1
    print(json.dumps([asdict(article) for article in articles], ensure_ascii=True, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
