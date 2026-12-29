"""Create an editorial preview from collected feed metadata."""
import argparse
from datetime import datetime, timedelta, timezone
import re
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from app.collectors.all_sources import collect_enabled

WAT = timezone(timedelta(hours=1), 'WAT')


def canonical_url(url: str) -> str:
    parts = urlsplit(url)
    query = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
             if not k.lower().startswith('utm_') and k.lower() not in ('fbclid', 'gclid')]
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), parts.path.rstrip('/'),
                       urlencode(sorted(query)), ''))


def headline_key(title: str) -> str:
    return ' '.join(re.findall(r'\w+', title.casefold()))


def group_reports(results: list[dict]) -> list[list[dict]]:
    groups = []
    urls, titles = {}, {}
    for result in results:
        if result['status'] != 'ok':
            continue
        for article in result.get('articles', []):
            url = canonical_url(article['url'])
            title = headline_key(article['title'])
            index = urls.get(url)
            if index is None and title:
                index = titles.get(title)
            if index is None:
                index = len(groups)
                groups.append([])
            if not any(canonical_url(a['url']) == url and a['source'] == article['source'] for a in groups[index]):
                groups[index].append(article)
            urls[url] = index
            if title:
                titles[title] = index
    return sorted(groups, key=lambda group: max(datetime.fromisoformat(a['published_at']) for a in group), reverse=True)


def markdown_text(value: str) -> str:
    return re.sub(r'([\\`*_{}\[\]<>])', r'\\\1', ' '.join(value.split()))


def render_briefing(results: list[dict], now: datetime) -> str:
    if now.tzinfo is None:
        raise ValueError('Briefing time must include a timezone')
    local = now.astimezone(WAT)
    groups = group_reports(results)
    lines = [f'# Nigerian news briefing preview — {local:%d %B %Y}', '',
             f'Generated {local:%H:%M} WAT. Newest reports first.', '',
             'Editorial review is required. Nigeria relevance and claims have not been verified.', '']
    if not groups:
        lines.append('No recent reports collected.')
    for i, group in enumerate(groups, 1):
        lines.append(f'## {i}. {markdown_text(group[0]["title"])}')
        for article in group:
            published = datetime.fromisoformat(article['published_at']).astimezone(WAT)
            lines.append(f'- {markdown_text(article["source"])} · {published:%d %b %H:%M} WAT')
            lines.append(f'  {markdown_text(article["title"])}')
            lines.append(f'  {article["url"]}')
        lines.append('')
    lines.extend(['## Source status', ''])
    for result in results:
        detail = result.get('error', result['status'])
        lines.append(f'- {markdown_text(result["source"])} — {markdown_text(detail)}')
    return '\n'.join(lines) + '\n'


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='Write Markdown to this file')
    args = parser.parse_args()
    results = collect_enabled()
    text = render_briefing(results, datetime.now(timezone.utc))
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding='utf-8')
        print(f'Briefing written to {args.output}')
    else:
        print(text)
    if any(r['status'] == 'failed' for r in results):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
