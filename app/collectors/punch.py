"""Punch public RSS collector preview."""
from dataclasses import asdict
import json
import sys

from app.collectors.rss import collect_feed, FeedError

FEED_URL = 'https://rss.punchng.com/v1/category/latest_news'


def main() -> int:
    try:
        articles = collect_feed(FEED_URL, 'Punch')
    except FeedError as exc:
        print(f'Punch collection failed: {exc}', file=sys.stderr)
        return 1
    print(json.dumps([asdict(article) for article in articles], ensure_ascii=True, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
