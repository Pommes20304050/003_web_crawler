"""Tests for Web Crawler utility functions and models."""
import pytest

from src.utils import (
    normalize_url,
    same_domain,
    is_valid_url,
    clean_text,
    format_duration,
)
from src.models import PageInfo, CrawlResult


class TestNormalizeUrl:
    def test_absolute_url_unchanged(self):
        assert normalize_url("https://example.com/foo") == "https://example.com/foo"

    def test_relative_path_resolved(self):
        assert normalize_url("/foo", "https://example.com") == "https://example.com/foo"

    def test_protocol_relative(self):
        assert normalize_url("//cdn.example.com/x", "https://example.com") == "https://cdn.example.com/x"

    def test_relative_to_base(self):
        assert normalize_url("about", "https://example.com/") == "https://example.com/about"

    def test_strips_fragment(self):
        assert normalize_url("https://example.com/foo#section") == "https://example.com/foo"

    def test_empty_url(self):
        assert normalize_url("") == ""


class TestSameDomain:
    def test_same(self):
        assert same_domain("https://example.com/a", "https://example.com/b")

    def test_different(self):
        assert not same_domain("https://example.com", "https://other.com")

    def test_subdomain_treated_different(self):
        assert not same_domain("https://example.com", "https://www.example.com")


class TestIsValidUrl:
    def test_http(self):
        assert is_valid_url("http://example.com")

    def test_https(self):
        assert is_valid_url("https://example.com/path")

    def test_no_scheme(self):
        assert not is_valid_url("example.com")

    def test_unsupported_scheme(self):
        assert not is_valid_url("ftp://example.com")

    def test_empty(self):
        assert not is_valid_url("")


class TestCleanText:
    def test_collapses_whitespace(self):
        assert clean_text("  hello   world  ") == "hello world"

    def test_handles_none(self):
        assert clean_text(None) == ""

    def test_empty(self):
        assert clean_text("") == ""


class TestFormatDuration:
    def test_seconds(self):
        assert format_duration(3.5) == "3.50s"

    def test_minutes(self):
        assert format_duration(125.0) == "2m 5.0s"


class TestModels:
    def test_pageinfo_to_dict(self):
        page = PageInfo(url="https://example.com", title="Example", links=["a"], depth=1, status_code=200)
        d = page.to_dict()
        assert d["url"] == "https://example.com"
        assert d["status_code"] == 200
        assert d["links"] == ["a"]

    def test_crawlresult_to_dict(self):
        page = PageInfo(url="https://example.com", title="t", links=[], depth=0, status_code=200)
        result = CrawlResult(pages=[page], total_links=0, duration=1.0, start_url="https://example.com", max_depth=2, max_pages=10)
        d = result.to_dict()
        assert d["total_pages"] == 1
        assert d["start_url"] == "https://example.com"
