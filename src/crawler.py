"""Web Crawler implementation using BFS."""
import time
from collections import deque
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser
from typing import Optional
import requests
from bs4 import BeautifulSoup

from .models import PageInfo, CrawlResult
from .utils import normalize_url, same_domain, is_valid_url, clean_text


class Crawler:
    def __init__(
        self,
        delay: float = 0.5,
        timeout: int = 10,
        user_agent: str = "PyCrawler/1.0",
        respect_robots: bool = True,
    ) -> None:
        self.delay = delay
        self.timeout = timeout
        self.user_agent = user_agent
        self.respect_robots = respect_robots
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": user_agent})
        self._robot_parsers: dict[str, Optional[RobotFileParser]] = {}

    def _get_robot_parser(self, base_url: str) -> Optional[RobotFileParser]:
        parsed = urlparse(base_url)
        origin = f"{parsed.scheme}://{parsed.netloc}"
        if origin in self._robot_parsers:
            return self._robot_parsers[origin]
        rp = RobotFileParser()
        robots_url = f"{origin}/robots.txt"
        try:
            rp.set_url(robots_url)
            rp.read()
            self._robot_parsers[origin] = rp
            return rp
        except Exception:
            self._robot_parsers[origin] = None
            return None

    def _can_fetch(self, url: str) -> bool:
        if not self.respect_robots:
            return True
        rp = self._get_robot_parser(url)
        if rp is None:
            return True
        return rp.can_fetch(self.user_agent, url)

    def _fetch_page(self, url: str) -> PageInfo:
        try:
            response = self.session.get(url, timeout=self.timeout, allow_redirects=True)
            content_type = response.headers.get("Content-Type", "")

            if "text/html" not in content_type:
                return PageInfo(
                    url=url,
                    title="",
                    links=[],
                    depth=0,
                    status_code=response.status_code,
                    content_type=content_type,
                )

            soup = BeautifulSoup(response.text, "lxml")

            title_tag = soup.find("title")
            title = clean_text(title_tag.get_text() if title_tag else "")

            meta_desc_tag = soup.find("meta", attrs={"name": lambda n: n and n.lower() == "description"})
            meta_desc = meta_desc_tag.get("content", "") if meta_desc_tag else None

            meta_kw_tag = soup.find("meta", attrs={"name": lambda n: n and n.lower() == "keywords"})
            meta_kw = meta_kw_tag.get("content", "") if meta_kw_tag else None

            links = []
            for a_tag in soup.find_all("a", href=True):
                href = a_tag["href"]
                normalized = normalize_url(href, url)
                if is_valid_url(normalized):
                    links.append(normalized)

            return PageInfo(
                url=url,
                title=title,
                links=list(dict.fromkeys(links)),  # deduplicate preserving order
                depth=0,
                status_code=response.status_code,
                meta_description=clean_text(meta_desc) if meta_desc else None,
                meta_keywords=clean_text(meta_kw) if meta_kw else None,
                content_type=content_type,
            )
        except requests.exceptions.Timeout:
            return PageInfo(url=url, title="", links=[], depth=0, status_code=0, error="Timeout")
        except requests.exceptions.ConnectionError as e:
            return PageInfo(url=url, title="", links=[], depth=0, status_code=0, error=f"ConnectionError: {e}")
        except Exception as e:
            return PageInfo(url=url, title="", links=[], depth=0, status_code=0, error=str(e))

    def crawl(self, url: str, max_depth: int = 3, max_pages: int = 50) -> CrawlResult:
        """BFS crawl starting from url, stays on same domain."""
        start_time = time.time()
        visited: set[str] = set()
        queue: deque[tuple[str, int]] = deque([(url, 0)])
        pages: list[PageInfo] = []
        total_links = 0

        while queue and len(pages) < max_pages:
            current_url, depth = queue.popleft()

            if current_url in visited:
                continue
            visited.add(current_url)

            if not self._can_fetch(current_url):
                continue

            page = self._fetch_page(current_url)
            page.depth = depth
            pages.append(page)
            total_links += len(page.links)

            if depth < max_depth:
                for link in page.links:
                    if link not in visited and same_domain(link, url):
                        queue.append((link, depth + 1))

            if self.delay > 0:
                time.sleep(self.delay)

        duration = time.time() - start_time
        return CrawlResult(
            pages=pages,
            total_links=total_links,
            duration=duration,
            start_url=url,
            max_depth=max_depth,
            max_pages=max_pages,
        )

    def fetch_single(self, url: str) -> PageInfo:
        """Fetch info for a single page."""
        page = self._fetch_page(url)
        return page
