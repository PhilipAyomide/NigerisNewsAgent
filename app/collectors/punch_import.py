"""Export recent Punch metadata as a Supabase SQL Editor import."""
import argparse
from pathlib import Path

from app.collectors.punch import FEED_URL
from app.collectors.rss import Article, FeedError, collect_feed


def sql_text(value: str) -> str:
    # PostgreSQL standard string literals escape apostrophes by doubling them.
    return "'" + value.replace("'", "''") + "'"


def make_import(articles: list[Article]) -> str:
    if not articles:
        raise ValueError('No recent articles to import')
    if any(article.source != 'Punch' for article in articles):
        raise ValueError('Only Punch articles can be imported here')
    rows = ',\n'.join(
        f'    ({sql_text(a.title)}, {sql_text(a.url)}, {sql_text(a.published_at)}::timestamptz)'
        for a in articles
    )
    return f"""-- Punch report metadata. Run in Supabase SQL Editor.
begin;
insert into newsroom.articles (source_id, title, url, published_at)
select s.id, a.title, a.url, a.published_at
from (values
{rows}
) as a(title, url, published_at)
join newsroom.sources s on s.name = 'Punch'
on conflict (url) do update set
    title = excluded.title,
    published_at = excluded.published_at;
commit;
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        articles = collect_feed(FEED_URL, 'Punch')
        sql = make_import(articles)
    except (FeedError, ValueError) as exc:
        print(f'Import not created: {exc}')
        return 1
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(sql, encoding='utf-8')
    print(f'Exported {len(articles)} reports to {args.output}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
