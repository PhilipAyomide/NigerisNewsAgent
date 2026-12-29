"""Primary outlets for the Nigerian newsroom."""
from dataclasses import dataclass


@dataclass(frozen=True)
class NewsSource:
    name: str
    website: str
    rss_url: str | None = None
    collection_enabled: bool = False


SOURCES = (
    NewsSource("Vanguard", "https://www.vanguardngr.com", "https://www.vanguardngr.com/feed/"),
    NewsSource("Punch", "https://punchng.com", "https://rss.punchng.com/v1/category/latest_news", True),
    NewsSource("Nigerian Tribune", "https://tribuneonlineng.com", "https://tribuneonlineng.com/feed/"),
    NewsSource("Premium Times", "https://www.premiumtimesng.com", "https://www.premiumtimesng.com/feed", True),
    NewsSource("Channels Television", "https://www.channelstv.com"),
    NewsSource("The Guardian Nigeria", "https://guardian.ng", "https://guardian.ng/feed/"),
    NewsSource("Daily Trust", "https://dailytrust.com", "https://dailytrust.com/feed/"),
)
