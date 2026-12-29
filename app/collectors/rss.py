"""Read RSS 2.0 feeds into short-lived article metadata."""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from urllib.error import HTTPError, URLError
from urllib.request import urlopen
from urllib.parse import urlsplit, urlunsplit
from xml.etree import ElementTree as ET


@dataclass(frozen=True)
class Article:
    source: str
    title: str
    url: str
    published_at: str
    categories: tuple[str, ...]


class FeedError(Exception):
    """A feed could not be retrieved or parsed."""


def parse_feed(data: bytes, source: str, *, now: datetime, limit: int = 2) -> list[Article]:
    if now.tzinfo is None or limit < 1:
        raise ValueError('Use a timezone-aware time and a positive limit')
    try:
        root = ET.fromstring(data)
    except ET.ParseError as exc:
        raise FeedError('Invalid RSS XML') from exc
    if root.tag != 'rss' or root.find('channel') is None:
        raise FeedError('Expected an RSS channel')
    candidates = []
    cutoff = now - timedelta(hours=24)
    for item in root.findall('./channel/item'):
        title = (item.findtext('title') or '').strip()
        link = (item.findtext('link') or '').strip()
        date = item.findtext('pubDate')
        try:
            parts = urlsplit(link)
            published = parsedate_to_datetime(date or '')
            if published.tzinfo is None:
                continue
            published = published.astimezone(timezone.utc)
        except (ValueError, TypeError, OverflowError):
            continue
        if not title or parts.scheme not in ('http', 'https') or not parts.netloc:
            continue
        if not cutoff <= published <= now:
            continue
        url = urlunsplit((parts.scheme, parts.netloc, parts.path, parts.query, ''))
        categories = tuple((c.text or '').strip() for c in item.findall('category') if (c.text or '').strip())
        candidates.append((published, Article(source, title, url, published.isoformat(), categories)))
    candidates.sort(key=lambda pair: pair[0], reverse=True)
    result, seen = [], set()
    for _, article in candidates:
        if article.url not in seen:
            seen.add(article.url)
            result.append(article)
            if len(result) == limit:
                break
    return result


def collect_feed(url: str, source: str, *, limit: int = 2) -> list[Article]:
    try:
        with urlopen(url, timeout=20) as response:
            data = response.read(5_000_001)
    except HTTPError as exc:
        raise FeedError(f'Feed returned HTTP {exc.code}') from exc
    except (URLError, TimeoutError, ValueError) as exc:
        raise FeedError('Feed connection failed') from exc
    if len(data) > 5_000_000:
        raise FeedError('Feed exceeds size limit')
    return parse_feed(data, source, now=datetime.now(timezone.utc), limit=limit)
