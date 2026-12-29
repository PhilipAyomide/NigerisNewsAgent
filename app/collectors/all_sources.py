"""Preview collection from currently enabled public feeds."""
from dataclasses import asdict
import json

from app.collectors.rss import collect_feed, FeedError
from app.sources import SOURCES


def collect_enabled():
    results = []
    for source in SOURCES:
        if not source.collection_enabled or not source.rss_url:
            results.append({'source': source.name, 'status': 'skipped'})
            continue
        try:
            articles = collect_feed(source.rss_url, source.name)
            results.append({'source': source.name, 'status': 'ok',
                            'articles': [asdict(a) for a in articles]})
        except FeedError as exc:
            results.append({'source': source.name, 'status': 'failed', 'error': str(exc)})
    return results


if __name__ == '__main__':
    results = collect_enabled()
    print(json.dumps(results, indent=2, ensure_ascii=True))
    raise SystemExit(1 if any(r['status'] == 'failed' for r in results) else 0)
