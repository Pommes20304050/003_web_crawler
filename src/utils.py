"""Utility functions for Web Crawler."""
import re
from urllib.parse import urljoin, urlparse
from typing import Optional


__all__ = [
    "normalize_url",
    "same_domain",
    "is_valid_url",
    "clean_text",
    "format_duration",
]


def normalize_url(url: str, base: str = "") -> str:
    """Normalize a URL relative to a base URL."""
    if not url:
        return ""
    url = url.strip()
    if url.startswith("//"):
        parsed_base = urlparse(base)
        url = f"{parsed_base.scheme}:{url}"
    elif url.startswith("/") and base:
        url = urljoin(base, url)
    elif not url.startswith(("http://", "https://")) and base:
        url = urljoin(base, url)
    # Remove fragments
    parsed = urlparse(url)
    url = parsed._replace(fragment="").geturl()
    return url


def same_domain(url1: str, url2: str) -> bool:
    """Check if two URLs belong to the same domain."""
    return urlparse(url1).netloc == urlparse(url2).netloc


def is_valid_url(url: str) -> bool:
    """Check if a URL is valid and http/https."""
    try:
        parsed = urlparse(url)
        return parsed.scheme in ("http", "https") and bool(parsed.netloc)
    except Exception:
        return False


def clean_text(text: Optional[str]) -> str:
    """Clean whitespace from text."""
    if not text:
        return ""
    return re.sub(r"\s+", " ", text).strip()


def format_duration(seconds: float) -> str:
    """Format seconds to human-readable duration."""
    if seconds < 60:
        return f"{seconds:.2f}s"
    minutes = int(seconds // 60)
    secs = seconds % 60
    return f"{minutes}m {secs:.1f}s"
