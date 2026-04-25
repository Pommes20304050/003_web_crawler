"""Package: Web Crawler."""
from .crawler import Crawler
from .models import PageInfo, CrawlResult

__all__ = ["Crawler", "PageInfo", "CrawlResult"]
__version__ = "1.0.0"
