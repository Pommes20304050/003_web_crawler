from dataclasses import dataclass, field
from typing import Optional


@dataclass
class PageInfo:
    url: str
    title: str
    links: list[str]
    depth: int
    status_code: int
    meta_description: Optional[str] = None
    meta_keywords: Optional[str] = None
    content_type: Optional[str] = None
    error: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "url": self.url,
            "title": self.title,
            "links": self.links,
            "depth": self.depth,
            "status_code": self.status_code,
            "meta_description": self.meta_description,
            "meta_keywords": self.meta_keywords,
            "content_type": self.content_type,
            "error": self.error,
        }


@dataclass
class CrawlResult:
    pages: list[PageInfo] = field(default_factory=list)
    total_links: int = 0
    duration: float = 0.0
    start_url: str = ""
    max_depth: int = 0
    max_pages: int = 0

    def to_dict(self) -> dict:
        return {
            "start_url": self.start_url,
            "total_pages": len(self.pages),
            "total_links": self.total_links,
            "duration": self.duration,
            "max_depth": self.max_depth,
            "pages": [p.to_dict() for p in self.pages],
        }
