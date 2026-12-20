#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "trafilatura>=2.0",
#   "httpx>=0.27",
#   "lxml>=5.0",
# ]
# ///
"""
crawl.py — precision + breadth web crawler for audit-signal gathering.

Additions in v1.1:
  - date / author / sitename metadata in index.jsonl
  - robots-blocked sources are recorded explicitly (never silently dropped)
  - optional --wayback fallback for blocked/failed sources
  - automatic near-duplicate detection (syndication) via title+content similarity
  - --emit-sources-md writes sumber_log.md straight from the manifest

Examples:
  uv run scripts/crawl.py https://example.com --depth 1 --max-pages 20 --output crawl_out
  uv run scripts/crawl.py https://site.com/news --depth 2 --include '/berita|/news' --wayback --emit-sources-md --output crawl_out
  uv run --with crawl4ai scripts/crawl.py https://spa.site --js --depth 1 --output crawl_out
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from collections import deque
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse, urldefrag, urlunparse
from urllib.robotparser import RobotFileParser

import httpx
import trafilatura
from lxml import html as lxml_html

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36 crawler/1.1"
)
SKIP_EXT = re.compile(
    r"\.(?:jpg|jpeg|png|gif|webp|svg|ico|pdf|zip|rar|7z|gz|tar|mp3|mp4|avi|mov|"
    r"webm|woff2?|ttf|eot|exe|dmg|iso|css|js|xml|json|rss|atom)(?:$|\?)",
    re.I,
)
BOILERPLATE = re.compile(
    r"^(?:account_circle|calendar_month|comment|print|info|share|bagikan|komentar)\b.*$"
    r"|^(?:Atur ukuran teks|Cetak|Baca juga|Simak Video|Lihat juga)\b.*$",
    re.I,
)


@dataclass
class Page:
    url: str
    status: int | None = None
    title: str = ""
    date: str = ""
    author: str = ""
    sitename: str = ""
    markdown: str = ""
    links: list[str] = field(default_factory=list)
    error: str | None = None
    via_wayback: bool = False
    elapsed_ms: int = 0


def normalize(url: str) -> str:
    url, _ = urldefrag(url.strip())
    p = urlparse(url)
    query = "&".join(
        kv for kv in p.query.split("&")
        if kv and not re.match(r"^(utm_|fbclid|gclid|mc_cid|mc_eid)", kv, re.I)
    )
    path = re.sub(r"/{2,}", "/", p.path) or "/"
    return urlunparse((p.scheme, p.netloc.lower(), path, "", query, ""))


def same_domain(a: str, b: str) -> bool:
    ha = urlparse(a).netloc.lower().removeprefix("www.")
    hb = urlparse(b).netloc.lower().removeprefix("www.")
    return ha == hb


def extract_links(html: str, base_url: str) -> list[str]:
    out: list[str] = []
    try:
        doc = lxml_html.fromstring(html)
    except Exception:
        return out
    for href in doc.xpath("//a/@href"):
        if not isinstance(href, str) or href.startswith(("mailto:", "javascript:", "tel:")):
            continue
        absu = normalize(urljoin(base_url, href))
        if urlparse(absu).scheme in ("http", "https"):
            out.append(absu)
    return list(dict.fromkeys(out))


def clean_markdown(md: str) -> str:
    lines = []
    for line in md.splitlines():
        s = line.strip()
        if s and BOILERPLATE.match(s):
            continue
        lines.append(line)
    return "\n".join(lines).strip()


def _norm_text(s: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", s.lower())


def similarity(a: str, b: str) -> float:
    sa, sb = set(_norm_text(a[:1500])), set(_norm_text(b[:1500]))
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


class Fetcher:
    def __init__(self, timeout: float, retries: int, js: bool,
                 respect_robots: bool, wayback: bool):
        self.timeout = timeout
        self.retries = retries
        self.js = js
        self.respect_robots = respect_robots
        self.wayback = wayback
        self.client = httpx.Client(
            headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"},
            follow_redirects=True,
            timeout=timeout,
        )
        self._robots: dict[str, RobotFileParser | None] = {}
        self._crawl4ai = None
        if js:
            try:
                from crawl4ai import AsyncWebCrawler  # noqa: F401
                self._crawl4ai = AsyncWebCrawler
            except Exception as e:
                print(f"[warn] --js requested but crawl4ai import failed: {e}", file=sys.stderr)

    def allowed(self, url: str) -> bool:
        if not self.respect_robots:
            return True
        host = urlparse(url).netloc
        if host not in self._robots:
            rp = RobotFileParser()
            rp.set_url(f"{urlparse(url).scheme}://{host}/robots.txt")
            try:
                rp.read()
                self._robots[host] = rp
            except Exception:
                self._robots[host] = None
        rp = self._robots[host]
        return rp is None or rp.can_fetch(UA, url)

    def fetch_http(self, url: str) -> tuple[int | None, str, str | None]:
        last_err = None
        for attempt in range(self.retries + 1):
            try:
                r = self.client.get(url)
                ctype = r.headers.get("content-type", "")
                if r.status_code >= 400:
                    return r.status_code, "", f"HTTP {r.status_code}"
                if "html" not in ctype and "xml" not in ctype:
                    return r.status_code, "", f"non-html content-type: {ctype}"
                return r.status_code, r.text, None
            except Exception as e:
                last_err = str(e)
                if attempt < self.retries:
                    time.sleep(1.5 * (attempt + 1))
        return None, "", last_err

    def _wayback_timestamp(self, url: str) -> str | None:
        """Ask the CDX API for the closest snapshot; None when no capture exists."""
        try:
            r = self.client.get(
                "https://web.archive.org/cdx/search/cdx",
                params={"url": url, "output": "json", "limit": "-1", "filter": "statuscode:200", "fl": "timestamp"},
                timeout=self.timeout * 2,
            )
            if r.status_code != 200:
                return None
            rows = r.json()
            if len(rows) < 2:
                return None
            return rows[-1][0]
        except Exception:
            return None

    def fetch_wayback(self, url: str) -> tuple[int | None, str, str | None]:
        ts = self._wayback_timestamp(url)
        if not ts:
            return None, "", "no-archive-snapshot"
        snap = f"https://web.archive.org/web/{ts}id_/{url}"
        try:
            r = self.client.get(snap, timeout=self.timeout * 2)
            if r.status_code >= 400 or "html" not in r.headers.get("content-type", ""):
                return r.status_code, "", f"wayback HTTP {r.status_code}"
            return r.status_code, r.text, None
        except Exception as e:
            return None, "", f"wayback error: {e}"

    def fetch_js(self, url: str) -> tuple[int | None, str, str | None]:
        if self._crawl4ai is None:
            return None, "", "crawl4ai not installed"
        import asyncio

        async def _run():
            async with self._crawl4ai() as crawler:
                return await crawler.arun(url=url)

        try:
            res = asyncio.run(_run())
            html = getattr(res, "html", "") or ""
            ok = getattr(res, "success", bool(html))
            return (200 if ok else None), html, None if ok else "crawl4ai failed"
        except Exception as e:
            return None, "", f"crawl4ai error: {e}"

    def get(self, url: str) -> Page:
        t0 = time.time()
        page = Page(url=url)
        blocked = not self.allowed(url)
        if blocked:
            page.error = "robots-blocked"
            if self.wayback:
                s, h, e = self.fetch_wayback(url)
                if h:
                    page.status, page.via_wayback, page.error = s, True, None
                    self._parse(page, h)
                    page.elapsed_ms = int((time.time() - t0) * 1000)
                    return page
                if e == "no-archive-snapshot":
                    page.error = "robots-blocked; no-archive-snapshot"
                else:
                    page.error = f"robots-blocked; fallback failed: {e}"
            page.elapsed_ms = int((time.time() - t0) * 1000)
            return page

        status, html, err = self.fetch_http(url)
        if self.js and (err or len(html) < 500):
            s2, h2, e2 = self.fetch_js(url)
            if h2:
                status, html, err = s2, h2, e2
        if (err or not html) and self.wayback:
            s2, h2, e2 = self.fetch_wayback(url)
            if h2:
                status, html, err, page.via_wayback = s2, h2, None, True
        page.status = status
        page.elapsed_ms = int((time.time() - t0) * 1000)
        if err or not html:
            page.error = err or "empty response"
            return page
        self._parse(page, html)
        return page

    def _parse(self, page: Page, html: str) -> None:
        try:
            md = trafilatura.extract(
                html, url=page.url, output_format="markdown",
                include_links=True, include_tables=True, favor_precision=True,
            ) or ""
            meta = trafilatura.extract_metadata(html, default_url=page.url)
            page.title = (meta.title if meta and meta.title else "") or ""
            page.date = (meta.date if meta and meta.date else "") or ""
            page.author = (meta.author if meta and meta.author else "") or ""
            page.sitename = (meta.sitename if meta and meta.sitename else "") or ""
            page.markdown = clean_markdown(md)
            page.links = extract_links(html, page.url)
        except Exception as e:
            page.error = f"extract error: {e}"


def slug(url: str, maxlen: int = 80) -> str:
    p = urlparse(url)
    s = f"{p.netloc}{p.path}"
    if p.query:
        s += "_" + p.query
    s = re.sub(r"[^A-Za-z0-9._-]+", "_", s).strip("_")
    if len(s) > maxlen:
        s = s[:maxlen]
    h = hashlib.sha1(url.encode()).hexdigest()[:8]
    return f"{s or 'page'}-{h}"


def write_sources_md(out_dir: Path, manifest: list[dict], seeds: list[str], args) -> None:
    lines = [
        "# Sumber log",
        "",
        f"- **Tanggal crawl:** {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        f"- **Seed:** {', '.join(seeds)}",
        f"- **Kedalaman:** {args.depth}; **maks halaman:** {args.max_pages}",
        f"- **Robots:** {'dihormati' if args.respect_robots else 'diabaikan'}; "
        f"**Wayback fallback:** {'aktif' if args.wayback else 'nonaktif'}",
        f"- **Include:** {args.include or '-'}; **Exclude:** {args.exclude or '-'}",
        "",
        "| URL | Status | Tanggal terbit | Judul | Karakter | Via wayback | Galat/duplikat |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in manifest:
        note = r.get("error") or (f"duplikat dari {r['duplicate_of']}" if r.get("duplicate_of") else "")
        lines.append(
            f"| {r['url']} | {r.get('status') or '-'} | {r.get('date') or '-'} | "
            f"{(r.get('title') or '')[:60]} | {r.get('chars', 0)} | "
            f"{'ya' if r.get('via_wayback') else '-'} | {note or '-'} |"
        )
    (out_dir / "sumber_log.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def run(args: argparse.Namespace) -> int:
    seeds = [normalize(u) for u in args.urls]
    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)
    include = re.compile(args.include) if args.include else None
    exclude = re.compile(args.exclude) if args.exclude else None

    fetcher = Fetcher(args.timeout, args.retries, args.js, args.respect_robots, args.wayback)

    def keep(u: str, seed: str) -> bool:
        if SKIP_EXT.search(u):
            return False
        if args.same_domain and not same_domain(u, seed):
            return False
        if include and not include.search(u):
            return False
        if exclude and exclude.search(u):
            return False
        return True

    visited: set[str] = set()
    manifest: list[dict] = []
    accepted: list[tuple[str, str]] = []  # (url, markdown) for near-dup check
    queue: deque[tuple[str, int, str]] = deque((s, 0, s) for s in seeds)
    pages_done = 0

    while queue and pages_done < args.max_pages:
        batch: list[tuple[str, int, str]] = []
        while queue and len(batch) < args.concurrency and pages_done + len(batch) < args.max_pages:
            url, depth, seed = queue.popleft()
            if url in visited:
                continue
            visited.add(url)
            batch.append((url, depth, seed))
        if not batch:
            break

        with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
            futs = {pool.submit(fetcher.get, u): (u, d, s) for u, d, s in batch}
            for fut in as_completed(futs):
                u, d, seed = futs[fut]
                page = fut.result()
                pages_done += 1
                dup_of = None
                if page.markdown:
                    for prev_url, prev_md in accepted:
                        if similarity(page.markdown, prev_md) >= args.dup_threshold:
                            dup_of = prev_url
                            break
                    if dup_of is None:
                        accepted.append((u, page.markdown))
                fname = slug(u) + ".md"
                if page.markdown and not dup_of:
                    header = f"# {page.title or u}\n\n> Source: {u}\n"
                    if page.date:
                        header += f"> Tanggal: {page.date}\n"
                    (out_dir / fname).write_text(
                        header + "\n" + page.markdown, encoding="utf-8"
                    )
                rec = {
                    "url": u,
                    "depth": d,
                    "status": page.status,
                    "title": page.title,
                    "date": page.date,
                    "author": page.author,
                    "sitename": page.sitename,
                    "chars": len(page.markdown),
                    "links_found": len(page.links),
                    "file": fname if (page.markdown and not dup_of) else None,
                    "duplicate_of": dup_of,
                    "via_wayback": page.via_wayback,
                    "error": page.error,
                    "elapsed_ms": page.elapsed_ms,
                }
                manifest.append(rec)
                tag = " DUP" if dup_of else ""
                print(
                    f"[{pages_done}/{args.max_pages}] d={d} status={page.status} "
                    f"chars={len(page.markdown)} date={page.date or '-'} {u}{tag}"
                    + (f"  ERR: {page.error}" if page.error else "")
                )
                if d < args.depth and page.links:
                    for link in page.links:
                        if link not in visited and keep(link, seed):
                            queue.append((link, d + 1, seed))

    (out_dir / "index.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in manifest), encoding="utf-8"
    )
    if args.emit_sources_md:
        write_sources_md(out_dir, manifest, seeds, args)
    ok = sum(1 for r in manifest if r["file"])
    blocked = sum(1 for r in manifest if (r.get("error") or "").startswith("robots-blocked"))
    dups = sum(1 for r in manifest if r.get("duplicate_of"))
    print(f"\nDone: {ok}/{len(manifest)} extracted, {dups} duplicates, {blocked} robots-blocked -> {out_dir}/")
    return 0


def main() -> None:
    ap = argparse.ArgumentParser(description="Precision+breadth crawler (Trafilatura, optional Crawl4AI).")
    ap.add_argument("urls", nargs="+", help="Seed URL(s)")
    ap.add_argument("--depth", type=int, default=1)
    ap.add_argument("--max-pages", type=int, default=20)
    ap.add_argument("--concurrency", type=int, default=4)
    ap.add_argument("--output", default="crawl_out")
    ap.add_argument("--include")
    ap.add_argument("--exclude")
    ap.add_argument("--same-domain", action="store_true", default=True)
    ap.add_argument("--any-domain", dest="same_domain", action="store_false")
    ap.add_argument("--js", action="store_true")
    ap.add_argument("--wayback", action="store_true",
                    help="Try web.archive.org snapshot when blocked or failed")
    ap.add_argument("--dup-threshold", type=float, default=0.8,
                    help="Jaccard similarity above which a page is marked duplicate")
    ap.add_argument("--emit-sources-md", action="store_true",
                    help="Write sumber_log.md from the manifest")
    ap.add_argument("--timeout", type=float, default=20.0)
    ap.add_argument("--retries", type=int, default=2)
    ap.add_argument("--respect-robots", action="store_true", default=True)
    ap.add_argument("--ignore-robots", dest="respect_robots", action="store_false")
    args = ap.parse_args()
    sys.exit(run(args))


if __name__ == "__main__":
    main()
