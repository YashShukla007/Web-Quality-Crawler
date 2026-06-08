"""
WebQualityCrawler — URL Classification & Web Content Quality Analyzer
======================================================================
A BFS-based web crawler that fetches pages from a seed URL, extracts
all internal links, classifies each URL using Regex patterns, evaluates
SEO metadata quality, scores page content, and produces a structured
CSV + JSON report.

Author : Yash Shukla
Purpose: Demonstrate web data quality analysis, Regex-based URL
         classification, BFS crawling, SEO evaluation, and structured
         data reporting — aligned with GlobalLogic ASE role.
"""

import re
import csv
import json
import time
import logging
from collections import deque
from urllib.parse import urlparse, urljoin, urldefrag
from datetime import datetime

import requests
from bs4 import BeautifulSoup

# ─────────────────────────────────────────────
# LOGGING
# ─────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S"
)
log = logging.getLogger("WebQualityCrawler")


# ─────────────────────────────────────────────
# REGEX RULE ENGINE  (core JD requirement)
# ─────────────────────────────────────────────
# Each rule: (label, compiled_regex, value_tag)
# value_tag: "low"  → these URLs add noise / irrelevant
#            "high" → these URLs are likely valuable
#            "medium" → neutral / review needed

REGEX_RULES = [
    # ── LOW VALUE ──────────────────────────────────────────────────────
    ("pagination",        re.compile(r'/page/\d+/?$|[?&]page=\d+|[?&]p=\d+',        re.I), "low"),
    ("session_tracking",  re.compile(r'[?&](session|sid|token|fbclid|gclid)=|[?&]utm_\w+=',  re.I), "low"),
    ("duplicate_print",   re.compile(r'/print/?$|[?&]print=',                         re.I), "low"),
    ("feed_xml",          re.compile(r'/feed/?$|\.xml$|/rss/?$|/atom/?$',             re.I), "low"),
    ("archive_date",      re.compile(r'/\d{4}/\d{2}/?$|/archive/',                    re.I), "low"),
    ("tag_category",      re.compile(r'/(tag|tags|category|categories|label)/',        re.I), "low"),
    ("login_auth",        re.compile(r'/(login|logout|signin|signup|register|auth)/?', re.I), "low"),
    ("admin_panel",       re.compile(r'/(admin|wp-admin|dashboard|backend|cpanel)/',   re.I), "low"),
    ("static_asset",      re.compile(r'\.(css|js|jpg|jpeg|png|gif|svg|ico|woff|ttf|pdf|zip)$', re.I), "low"),
    ("search_query",      re.compile(r'[?&](q|query|search|s|keyword)=',              re.I), "low"),

    # ── HIGH VALUE ─────────────────────────────────────────────────────
    ("product_page",      re.compile(r'/(product|products|item|shop|store|buy)/',     re.I), "high"),
    ("article_blog",      re.compile(r'/(blog|article|articles|post|posts|news)/',    re.I), "high"),
    ("about_contact",     re.compile(r'/(about|contact|team|careers|jobs)/?',         re.I), "high"),
    ("documentation",     re.compile(r'/(docs|documentation|guide|tutorial|help)/',   re.I), "high"),
    ("landing_page",      re.compile(r'/(landing|lp|offer|promo|campaign)/',          re.I), "high"),

    # ── MEDIUM VALUE ───────────────────────────────────────────────────
    ("homepage",          re.compile(r'^https?://[^/]+/?$',                            re.I), "medium"),
    ("deep_path",         re.compile(r'(/[^/]+){4,}',                                 re.I), "medium"),
]


def classify_url(url: str) -> dict:
    """
    Run all Regex rules against a URL.
    Returns the first matching rule's label + value_tag,
    or 'uncategorized' / 'medium' if nothing matches.
    """
    for label, pattern, value_tag in REGEX_RULES:
        if pattern.search(url):
            return {"category": label, "value": value_tag}
    return {"category": "uncategorized", "value": "medium"}


# ─────────────────────────────────────────────
# SEO METADATA EVALUATOR
# ─────────────────────────────────────────────

def evaluate_seo(soup: BeautifulSoup, url: str) -> dict:
    """
    Extract and score SEO signals from a parsed HTML page.
    Scoring rubric (each out of stated max, total /100):
      title present & length     → 20 pts
      meta description present   → 20 pts
      h1 present & single        → 15 pts
      canonical tag present      → 10 pts
      meta robots / indexable    → 10 pts
      og:title / og:description  → 10 pts
      structured data (JSON-LD)  → 10 pts
      keyword in title           → 5 pts  (domain keyword heuristic)
    """
    issues = []
    score = 0

    # — Title —
    title_tag = soup.find("title")
    title_text = title_tag.get_text(strip=True) if title_tag else ""
    if title_text:
        if 30 <= len(title_text) <= 60:
            score += 20
        elif 10 <= len(title_text) < 30 or 60 < len(title_text) <= 80:
            score += 12
            issues.append(f"Title length {len(title_text)} chars (ideal 30-60)")
        else:
            score += 4
            issues.append(f"Title too short/long: {len(title_text)} chars")
    else:
        issues.append("Missing <title> tag")

    # — Meta Description —
    meta_desc = soup.find("meta", attrs={"name": re.compile("description", re.I)})
    desc_text = meta_desc.get("content", "").strip() if meta_desc else ""
    if desc_text:
        if 50 <= len(desc_text) <= 160:
            score += 20
        else:
            score += 10
            issues.append(f"Meta description length {len(desc_text)} chars (ideal 50-160)")
    else:
        issues.append("Missing meta description")

    # — H1 —
    h1_tags = soup.find_all("h1")
    if len(h1_tags) == 1:
        score += 15
    elif len(h1_tags) > 1:
        score += 7
        issues.append(f"Multiple H1 tags ({len(h1_tags)}) — should have exactly one")
    else:
        issues.append("Missing H1 tag")

    # — Canonical —
    canonical = soup.find("link", attrs={"rel": "canonical"})
    if canonical and canonical.get("href"):
        score += 10
    else:
        issues.append("Missing canonical tag")

    # — Meta Robots —
    robots = soup.find("meta", attrs={"name": re.compile("robots", re.I)})
    robots_content = robots.get("content", "").lower() if robots else ""
    if "noindex" in robots_content:
        issues.append("Page is noindex — will not be crawled")
    else:
        score += 10  # indexable (default if no robots tag)

    # — Open Graph —
    og_title = soup.find("meta", attrs={"property": "og:title"})
    og_desc  = soup.find("meta", attrs={"property": "og:description"})
    if og_title and og_desc:
        score += 10
    elif og_title or og_desc:
        score += 5
        issues.append("Partial Open Graph tags (og:title or og:description missing)")
    else:
        issues.append("Missing Open Graph tags")

    # — Structured Data (JSON-LD) —
    json_ld = soup.find("script", attrs={"type": "application/ld+json"})
    if json_ld:
        score += 10

    # — Domain keyword in title (heuristic) —
    domain = urlparse(url).netloc.replace("www.", "").split(".")[0].lower()
    if domain and title_text and domain in title_text.lower():
        score += 5

    return {
        "title": title_text[:80] if title_text else "",
        "meta_description": desc_text[:160] if desc_text else "",
        "h1_count": len(h1_tags),
        "h1_text": h1_tags[0].get_text(strip=True)[:80] if h1_tags else "",
        "has_canonical": bool(canonical),
        "has_og_tags": bool(og_title),
        "has_json_ld": bool(json_ld),
        "seo_score": min(score, 100),
        "seo_issues": " | ".join(issues) if issues else "None"
    }


# ─────────────────────────────────────────────
# CONTENT QUALITY EVALUATOR
# ─────────────────────────────────────────────

def evaluate_content(soup: BeautifulSoup) -> dict:
    """
    Assess content quality signals on the page:
      - Word count (thin content < 300 words)
      - Image alt text coverage
      - Internal/external link ratio
      - Presence of structured headings (H2, H3)
      - Duplicate boilerplate ratio (nav/footer vs body text)
    """
    # Strip nav, header, footer for body text analysis
    for tag in soup.find_all(["nav", "header", "footer", "script", "style"]):
        tag.decompose()

    body_text = soup.get_text(separator=" ", strip=True)
    words = re.findall(r'\b\w+\b', body_text)
    word_count = len(words)

    images = soup.find_all("img")
    images_with_alt = [img for img in images if img.get("alt", "").strip()]
    alt_coverage = round(len(images_with_alt) / len(images) * 100, 1) if images else 100.0

    h2_count = len(soup.find_all("h2"))
    h3_count = len(soup.find_all("h3"))

    content_score = 0
    content_issues = []

    if word_count >= 600:
        content_score += 40
    elif word_count >= 300:
        content_score += 25
        content_issues.append(f"Thin content: {word_count} words (recommended 600+)")
    else:
        content_issues.append(f"Very thin content: {word_count} words")

    if alt_coverage >= 90:
        content_score += 30
    elif alt_coverage >= 60:
        content_score += 15
        content_issues.append(f"Image alt coverage only {alt_coverage}%")
    else:
        content_issues.append(f"Poor image alt coverage: {alt_coverage}%")

    if h2_count >= 2:
        content_score += 30
    elif h2_count == 1:
        content_score += 15
        content_issues.append("Only 1 H2 tag — add more structured headings")
    else:
        content_issues.append("No H2 headings found")

    return {
        "word_count": word_count,
        "image_count": len(images),
        "alt_coverage_pct": alt_coverage,
        "h2_count": h2_count,
        "h3_count": h3_count,
        "content_score": content_score,
        "content_issues": " | ".join(content_issues) if content_issues else "None"
    }


# ─────────────────────────────────────────────
# LINK EXTRACTOR
# ─────────────────────────────────────────────

def extract_links(soup: BeautifulSoup, base_url: str, domain: str) -> tuple[list, list]:
    """
    Extract all <a href> links from a page.
    Returns (internal_links, external_links) as clean absolute URLs.
    """
    internal, external = [], []
    for a_tag in soup.find_all("a", href=True):
        href = a_tag["href"].strip()
        # Remove fragment identifiers
        href, _ = urldefrag(href)
        if not href or href.startswith(("javascript:", "mailto:", "tel:")):
            continue
        absolute = urljoin(base_url, href)
        parsed = urlparse(absolute)
        if parsed.scheme not in ("http", "https"):
            continue
        if parsed.netloc == domain:
            internal.append(absolute)
        else:
            external.append(absolute)
    return internal, external


# ─────────────────────────────────────────────
# BFS CRAWLER  (core algorithm)
# ─────────────────────────────────────────────

class WebQualityCrawler:
    """
    BFS-based web crawler.

    Why BFS (Breadth-First Search)?
    --------------------------------
    BFS explores all URLs at depth 1 (direct links from seed) before
    going to depth 2, 3, etc. This mirrors how search engine crawlers
    prioritize high-authority pages (closer to the homepage) before
    deeper, less-linked pages. It ensures we analyze the most important
    pages first and don't get trapped in deep rabbit holes.

    Contrast with DFS: DFS would follow one link chain all the way down
    before backtracking — risky for web crawling as it can get stuck in
    infinite pagination or deep archive paths.
    """

    def __init__(self, seed_url: str, max_pages: int = 20, delay: float = 1.0):
        self.seed_url     = seed_url
        self.max_pages    = max_pages
        self.delay        = delay                     # polite crawl delay (seconds)
        self.domain       = urlparse(seed_url).netloc
        # Also track the resolved domain after redirect (populated on first fetch)
        self.resolved_domain = None
        self.visited      = set()
        self.queue        = deque([seed_url])         # BFS queue
        self.results      = []
        self.session      = requests.Session()
        self.session.headers.update({
            "User-Agent": "WebQualityCrawler/1.0 (Educational; Yash Shukla)"
        })

    def fetch(self, url: str) -> tuple[int, BeautifulSoup | None, float]:
        """Fetch a URL. Returns (status_code, soup, response_time_ms)."""
        try:
            t0 = time.time()
            resp = self.session.get(url, timeout=10, allow_redirects=True)
            elapsed = round((time.time() - t0) * 1000, 1)
            # Capture resolved domain after any redirects (e.g. toscrape.com → books.toscrape.com)
            if self.resolved_domain is None:
                self.resolved_domain = urlparse(resp.url).netloc
                if self.resolved_domain != self.domain:
                    log.info(f"Redirect detected: {self.domain} → {self.resolved_domain} (updating domain)")
                    self.domain = self.resolved_domain
            # Accept html or any response that might be html
            content_type = resp.headers.get("Content-Type", "")
            if content_type and "text/html" not in content_type and "application/xhtml" not in content_type:
                return resp.status_code, None, elapsed
            soup = BeautifulSoup(resp.text, "html.parser")
            return resp.status_code, soup, elapsed
        except requests.RequestException as e:
            log.warning(f"Fetch error {url}: {e}")
            return 0, None, 0.0

    def crawl(self) -> list[dict]:
        """
        Main BFS crawl loop.
        For each URL in the queue:
          1. Fetch the page
          2. Classify URL via Regex
          3. Evaluate SEO metadata
          4. Evaluate content quality
          5. Extract links → enqueue unvisited internal links
          6. Record full result row
        """
        log.info(f"Starting BFS crawl from: {self.seed_url}")
        log.info(f"Max pages: {self.max_pages} | Delay: {self.delay}s")

        while self.queue and len(self.visited) < self.max_pages:
            url = self.queue.popleft()

            if url in self.visited:
                continue
            self.visited.add(url)

            depth = self._estimate_depth(url)
            log.info(f"[{len(self.visited):>3}/{self.max_pages}] Crawling (depth={depth}): {url}")

            status, soup, response_ms = self.fetch(url)

            # URL classification (Regex engine)
            classification = classify_url(url)

            row = {
                "url": url,
                "depth": depth,
                "status_code": status,
                "response_ms": response_ms,
                "url_category": classification["category"],
                "url_value": classification["value"],
                "crawl_recommendation": self._recommend(classification["value"], status),
            }

            if soup:
                seo     = evaluate_seo(soup, url)
                content = evaluate_content(soup)
                row.update(seo)
                row.update(content)

                internal_links, external_links = extract_links(soup, url, self.domain)
                row["internal_links_found"] = len(internal_links)
                row["external_links_found"] = len(external_links)

                # Enqueue new internal links (BFS)
                for link in internal_links:
                    clean, _ = urldefrag(link)
                    if clean not in self.visited and clean not in self.queue:
                        self.queue.append(clean)
            else:
                row.update({k: "" for k in [
                    "title", "meta_description", "h1_count", "h1_text",
                    "has_canonical", "has_og_tags", "has_json_ld",
                    "seo_score", "seo_issues",
                    "word_count", "image_count", "alt_coverage_pct",
                    "h2_count", "h3_count", "content_score", "content_issues",
                    "internal_links_found", "external_links_found"
                ]})

            self.results.append(row)
            time.sleep(self.delay)

        log.info(f"Crawl complete. Pages analyzed: {len(self.results)}")
        return self.results

    def _estimate_depth(self, url: str) -> int:
        """Count path segments as a proxy for crawl depth."""
        path = urlparse(url).path
        return len([p for p in path.split("/") if p])

    def _recommend(self, value: str, status: int) -> str:
        """Generate a crawl action recommendation."""
        if status not in (200, 0):
            return "REMOVE — broken/redirect"
        if value == "low":
            return "EXCLUDE — low value URL"
        if value == "high":
            return "INCLUDE — high value URL"
        return "REVIEW — manual evaluation needed"


# ─────────────────────────────────────────────
# REPORT GENERATOR
# ─────────────────────────────────────────────

def generate_report(results: list[dict], output_dir: str = "."):
    """
    Write two output files:
      1. quality_report.csv  — full row-level data for spreadsheet analysis
      2. summary_report.json — aggregated stats + top issues for stakeholders
    """
    if not results:
        log.warning("No results to report.")
        return

    csv_path  = f"{output_dir}/quality_report.csv"
    json_path = f"{output_dir}/summary_report.json"

    # ── CSV ──
    fieldnames = list(results[0].keys())
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)
    log.info(f"CSV report written: {csv_path}")

    # ── JSON Summary ──
    total = len(results)
    by_value = {"high": 0, "medium": 0, "low": 0}
    by_category = {}
    seo_scores, content_scores = [], []
    broken, excluded, included = 0, 0, 0
    top_issues = []

    for r in results:
        v = r.get("url_value", "medium")
        by_value[v] = by_value.get(v, 0) + 1

        cat = r.get("url_category", "uncategorized")
        by_category[cat] = by_category.get(cat, 0) + 1

        rec = r.get("crawl_recommendation", "")
        if "REMOVE"  in rec: broken   += 1
        if "EXCLUDE" in rec: excluded += 1
        if "INCLUDE" in rec: included += 1

        if isinstance(r.get("seo_score"), (int, float)):
            seo_scores.append(r["seo_score"])
        if isinstance(r.get("content_score"), (int, float)):
            content_scores.append(r["content_score"])

        issues = r.get("seo_issues", "")
        if issues and issues != "None":
            for issue in issues.split(" | "):
                top_issues.append({"url": r["url"], "issue": issue})

    summary = {
        "crawl_metadata": {
            "seed_url": results[0]["url"] if results else "",
            "timestamp": datetime.now().isoformat(),
            "total_pages_crawled": total,
        },
        "url_quality_distribution": by_value,
        "url_category_breakdown": dict(sorted(by_category.items(), key=lambda x: -x[1])),
        "crawl_recommendations": {
            "include_high_value": included,
            "exclude_low_value": excluded,
            "remove_broken": broken,
            "manual_review": total - included - excluded - broken,
        },
        "seo_health": {
            "avg_seo_score": round(sum(seo_scores) / len(seo_scores), 1) if seo_scores else 0,
            "pages_below_50": sum(1 for s in seo_scores if s < 50),
            "pages_above_80": sum(1 for s in seo_scores if s >= 80),
        },
        "content_health": {
            "avg_content_score": round(sum(content_scores) / len(content_scores), 1) if content_scores else 0,
            "thin_content_pages": sum(1 for r in results if isinstance(r.get("word_count"), int) and r["word_count"] < 300),
        },
        "top_seo_issues": top_issues[:10],
    }

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    log.info(f"JSON summary written: {json_path}")

    # ── Console Summary ──
    print("\n" + "═"*60)
    print("  WebQualityCrawler — CRAWL SUMMARY")
    print("═"*60)
    print(f"  Total pages crawled   : {total}")
    print(f"  High-value URLs       : {by_value['high']}")
    print(f"  Low-value URLs        : {by_value['low']}")
    print(f"  Broken/redirect URLs  : {broken}")
    print(f"  Avg SEO score         : {summary['seo_health']['avg_seo_score']} / 100")
    print(f"  Thin content pages    : {summary['content_health']['thin_content_pages']}")
    print(f"  Reports saved to      : {output_dir}/")
    print("═"*60 + "\n")


# ─────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    import sys
    import os

    seed = sys.argv[1] if len(sys.argv) > 1 else "https://books.toscrape.com"
    max_pages = int(sys.argv[2]) if len(sys.argv) > 2 else 15

    output_dir = "reports"
    os.makedirs(output_dir, exist_ok=True)

    crawler = WebQualityCrawler(seed_url=seed, max_pages=max_pages, delay=0.8)
    results = crawler.crawl()
    generate_report(results, output_dir=output_dir)
