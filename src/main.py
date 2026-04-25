#!/usr/bin/env python3
"""
Web Crawler CLI — recursively crawls websites and maps all pages.
"""
import json
import csv
import sys
import time
from pathlib import Path
from typing import Optional

import click
from rich.console import Console
from rich.table import Table
from rich.tree import Tree
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich import box

from .crawler import Crawler
from .utils import format_duration, is_valid_url

console = Console()


@click.group()
@click.version_option("1.0.0", prog_name="webcrawler")
def cli():
    """Web Crawler — maps websites, extracts links and metadata."""
    pass


@cli.command()
@click.argument("url")
@click.option("--max-pages", "-p", default=50, show_default=True, help="Maximum number of pages to crawl")
@click.option("--max-depth", "-d", default=3, show_default=True, help="Maximum link depth to follow from the start URL")
@click.option("--delay", default=0.5, show_default=True, help="Seconds to wait between requests (be polite!)")
@click.option("--output", "-o", default=None, help="Save results to this file (extension determines format: .json or .csv)")
@click.option("--format", "-f", "fmt", type=click.Choice(["json", "csv", "table"]), default="table", show_default=True, help="Output format when not saving to file")
@click.option("--no-robots", is_flag=True, help="Ignore robots.txt restrictions (use responsibly)")
def crawl(url: str, max_pages: int, max_depth: int, delay: float, output: Optional[str], fmt: str, no_robots: bool) -> None:
    """Crawl a website recursively, collecting page info and links.

    \b
    Examples:
      webcrawler crawl https://example.com
      webcrawler crawl https://example.com --max-pages 100 --max-depth 4
      webcrawler crawl https://example.com --output sitemap.json
      webcrawler crawl https://example.com --format csv --output report.csv
    """
    if not is_valid_url(url):
        console.print(f"[bold red]Error:[/bold red] Invalid URL: {url}")
        sys.exit(1)

    crawler = Crawler(delay=delay, respect_robots=not no_robots)

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
        transient=True,
    ) as progress:
        task = progress.add_task(f"Crawling [cyan]{url}[/cyan] ...", total=None)
        result = crawler.crawl(url, max_depth=max_depth, max_pages=max_pages)
        progress.update(task, description="[green]Done![/green]")

    console.print()
    console.print(Panel(
        f"[bold]Start URL  :[/bold] [blue]{result.start_url}[/blue]\n"
        f"[bold]Pages found:[/bold] [green]{len(result.pages)}[/green]\n"
        f"[bold]Total links:[/bold] {result.total_links}\n"
        f"[bold]Duration   :[/bold] {format_duration(result.duration)}",
        title="[bold green]Crawl Complete[/bold green]",
        box=box.ROUNDED,
    ))
    console.print()

    # Determine output format
    if output:
        ext = Path(output).suffix.lower()
        if ext == ".json":
            fmt = "json"
        elif ext == ".csv":
            fmt = "csv"

    if fmt == "json":
        data = json.dumps(result.to_dict(), indent=2, ensure_ascii=False)
        if output:
            Path(output).write_text(data, encoding="utf-8")
            console.print(f"[green]Saved JSON to[/green] [cyan]{output}[/cyan]")
        else:
            console.print(data)

    elif fmt == "csv":
        rows = []
        for p in result.pages:
            rows.append({
                "url": p.url,
                "title": p.title,
                "depth": p.depth,
                "status_code": p.status_code,
                "num_links": len(p.links),
                "meta_description": p.meta_description or "",
                "error": p.error or "",
            })
        if output:
            with open(output, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=rows[0].keys() if rows else [])
                writer.writeheader()
                writer.writerows(rows)
            console.print(f"[green]Saved CSV to[/green] [cyan]{output}[/cyan]")
        else:
            writer = csv.DictWriter(sys.stdout, fieldnames=rows[0].keys() if rows else [])
            writer.writeheader()
            writer.writerows(rows)

    else:  # table
        table = Table(title=f"Crawl Results: {url}", box=box.ROUNDED)
        table.add_column("Depth", style="cyan", justify="center", width=6)
        table.add_column("Status", style="bold", justify="center", width=8)
        table.add_column("Links", justify="center", width=7)
        table.add_column("Title", style="green", max_width=40)
        table.add_column("URL", style="blue", max_width=60)

        for page in result.pages:
            status_style = "green" if 200 <= page.status_code < 300 else "red" if page.status_code >= 400 else "yellow"
            status_str = str(page.status_code) if page.status_code else "ERR"
            table.add_row(
                str(page.depth),
                f"[{status_style}]{status_str}[/{status_style}]",
                str(len(page.links)),
                page.title or "[dim]—[/dim]",
                page.url,
            )

        console.print(table)

        if output:
            data = json.dumps(result.to_dict(), indent=2, ensure_ascii=False)
            Path(output).write_text(data, encoding="utf-8")
            console.print(f"[green]Saved JSON to[/green] [cyan]{output}[/cyan]")


@cli.command("map")
@click.argument("url")
@click.option("--max-pages", "-p", default=30, show_default=True, help="Maximum pages to crawl for the site map")
@click.option("--max-depth", "-d", default=2, show_default=True, help="Maximum depth for the site tree")
@click.option("--delay", default=0.5, show_default=True, help="Seconds to wait between requests")
def map_site(url: str, max_pages: int, max_depth: int, delay: float) -> None:
    """Show the site structure as a visual tree.

    \b
    Example:
      webcrawler map https://example.com
    """
    if not is_valid_url(url):
        console.print(f"[bold red]Error:[/bold red] Invalid URL: {url}")
        sys.exit(1)

    crawler = Crawler(delay=delay)

    with Progress(SpinnerColumn(), TextColumn("{task.description}"), console=console, transient=True) as progress:
        progress.add_task(f"Building site map for [cyan]{url}[/cyan] ...", total=None)
        result = crawler.crawl(url, max_depth=max_depth, max_pages=max_pages)

    # Build tree by depth
    pages_by_url = {p.url: p for p in result.pages}
    children: dict[str, list[str]] = {p.url: [] for p in result.pages}
    for page in result.pages:
        if page.depth == 0:
            continue
        parent_candidates = [
            p for p in result.pages
            if p.depth == page.depth - 1 and page.url in p.links
        ]
        if parent_candidates:
            parent = parent_candidates[0].url
            children[parent].append(page.url)

    tree = Tree(f"[bold blue]{url}[/bold blue]")

    def add_to_tree(node: Tree, page_url: str, depth: int) -> None:
        if depth > max_depth:
            return
        for child_url in children.get(page_url, []):
            page = pages_by_url.get(child_url)
            label = f"[green]{page.title or child_url}[/green] [dim]{child_url}[/dim]" if page else child_url
            subtree = node.add(label)
            add_to_tree(subtree, child_url, depth + 1)

    add_to_tree(tree, url, 0)
    console.print(tree)
    console.print(f"\n[dim]Total pages: {len(result.pages)} | Duration: {format_duration(result.duration)}[/dim]")


@cli.command()
@click.argument("url")
@click.option("--timeout", "-t", default=10, show_default=True, help="Request timeout in seconds")
def check(url: str, timeout: int) -> None:
    """Fetch and display detailed info for a single page.

    \b
    Example:
      webcrawler check https://example.com/about
    """
    if not is_valid_url(url):
        console.print(f"[bold red]Error:[/bold red] Invalid URL: {url}")
        sys.exit(1)

    crawler = Crawler(timeout=timeout)
    t0 = time.time()
    page = crawler.fetch_single(url)
    elapsed = time.time() - t0

    status_style = "green" if 200 <= page.status_code < 300 else "red"

    console.print(Panel(
        f"[bold]URL         :[/bold] [blue]{page.url}[/blue]\n"
        f"[bold]Status      :[/bold] [{status_style}]{page.status_code}[/{status_style}]\n"
        f"[bold]Title       :[/bold] {page.title or '[dim]—[/dim]'}\n"
        f"[bold]Description :[/bold] {page.meta_description or '[dim]—[/dim]'}\n"
        f"[bold]Keywords    :[/bold] {page.meta_keywords or '[dim]—[/dim]'}\n"
        f"[bold]Content-Type:[/bold] {page.content_type or '[dim]—[/dim]'}\n"
        f"[bold]Links found :[/bold] {len(page.links)}\n"
        f"[bold]Fetch time  :[/bold] {elapsed:.3f}s",
        title="[bold]Page Info[/bold]",
        box=box.ROUNDED,
    ))

    if page.error:
        console.print(f"[bold red]Error:[/bold red] {page.error}")

    if page.links:
        table = Table(title=f"Links ({len(page.links)})", box=box.SIMPLE)
        table.add_column("#", style="dim", width=4)
        table.add_column("URL", style="blue")
        for i, link in enumerate(page.links[:20], 1):
            table.add_row(str(i), link)
        console.print(table)
        if len(page.links) > 20:
            console.print(f"[dim]... and {len(page.links) - 20} more[/dim]")


if __name__ == "__main__":
    cli()
