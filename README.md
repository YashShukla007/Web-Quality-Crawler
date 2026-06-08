# WebQualityCrawler
### URL Classification & Web Content Quality Analyzer

> **Built by Yash Shukla** | Python | BFS | Regex | SEO Analysis | Data Quality Reporting

---

## What This Project Does

WebQualityCrawler is a BFS-based web crawler that:
1. **Crawls** a website starting from a seed URL using Breadth-First Search
2. **Classifies** every discovered URL using a Regex rule engine (15 rules)
3. **Evaluates** SEO metadata quality on every page (score out of 100)
4. **Evaluates** content quality (word count, alt text, headings)
5. **Generates** a structured CSV + JSON report with crawl recommendations

---

## Tech Stack

| Area | Tools / Concepts |
|---|---|
| Language | Python 3.11 |
| Web Fetching | `requests`, `BeautifulSoup4` |
| URL Classification | `re` (Regular Expressions) |
| Crawl Algorithm | BFS using `collections.deque` |
| Data Output | `csv`, `json` |
| SEO Parsing | HTML metadata extraction |

---

## How to Run

```bash
# Install dependencies
pip install requests beautifulsoup4

# Run on any website (default: 15 pages)
python crawler.py https://books.toscrape.com 15

# Reports are saved to /reports/
#   quality_report.csv
#   summary_report.json
```

---

## Project Architecture

```
Web-Quality-Crawler/
│
├── crawler.py              # Main crawler — BFS engine + all analyzers
├── mock_run.py             # Demo runner with simulated crawl data
├── README.md               # Documentation + interview Q&A
├── .gitignore              # Excludes venv and live reports
│
├── sample_reports/         # Pre-generated demo output (always available)
│   ├── quality_report.csv      # Row-level data for every crawled URL
│   └── summary_report.json     # Aggregated stats + top issues
│
└── reports/                # Live output — generated on every crawler run
    ├── quality_report.csv
    └── summary_report.json
```

---

## Core Components Explained

### 1. Regex Rule Engine (15 Rules)

The heart of the project. Every URL is matched against 15 compiled
Regex patterns, each labelled as `low`, `medium`, or `high` value.

```python
REGEX_RULES = [
    ("pagination",       re.compile(r'/page/\d+/?$|[?&]page=\d+'), "low"),
    ("session_tracking", re.compile(r'[?&](utm_|fbclid|gclid)='),  "low"),
    ("product_page",     re.compile(r'/(product|shop|buy)/'),       "high"),
    ("article_blog",     re.compile(r'/(blog|article|post)/'),      "high"),
    # ... 11 more rules
]
```

**Why compiled Regex?**
`re.compile()` pre-processes the pattern into a finite automaton once,
so repeated matching across thousands of URLs is much faster than
calling `re.search()` with a raw string each time.

---

### 2. BFS Crawler (Why BFS and not DFS?)

```
Seed URL (depth 0)
    ├── /products/        (depth 1)  ← BFS visits ALL depth-1 first
    ├── /blog/            (depth 1)
    ├── /about            (depth 1)
    │
    ├── /products/item-1  (depth 2)  ← then depth-2
    ├── /products/item-2  (depth 2)
    └── /blog/post-1      (depth 2)
```

**BFS** uses a FIFO queue (`deque`). It explores all links at the
current depth before going deeper — this mirrors how search engine
crawlers (Googlebot) work, prioritizing high-authority pages (those
close to the homepage) before deep/obscure pages.

**DFS** would use a stack (LIFO) and follow one chain all the way
down before backtracking — risky for web crawling because it can get
trapped in infinite pagination chains (/page/1 → /page/2 → /page/3...)

---

### 3. SEO Metadata Evaluator (Score /100)

Each page is scored on 8 SEO signals:

| Signal | Max Score | Check |
|---|---|---|
| Title tag (30-60 chars) | 20 | Present + optimal length |
| Meta description (50-160 chars) | 20 | Present + optimal length |
| Single H1 tag | 15 | Exactly one H1 |
| Canonical tag | 10 | `<link rel="canonical">` present |
| Robots indexable | 10 | No `noindex` directive |
| Open Graph tags | 10 | `og:title` + `og:description` |
| JSON-LD structured data | 10 | `<script type="application/ld+json">` |
| Domain keyword in title | 5 | Heuristic brand signal |

---

### 4. Content Quality Evaluator (Score /100)

| Signal | Max Score | Threshold |
|---|---|---|
| Word count | 40 | ≥600 words = full score |
| Image alt text coverage | 30 | ≥90% images have alt text |
| H2 heading structure | 30 | ≥2 H2 headings |

---

### 5. Crawl Recommendation Engine

Every URL gets one of 4 decisions:

| Recommendation | Condition |
|---|---|
| `INCLUDE — high value URL` | value=high AND status=200 |
| `EXCLUDE — low value URL` | value=low (Regex matched) |
| `REMOVE — broken/redirect` | status ≠ 200 |
| `REVIEW — manual evaluation` | value=medium |

---

## Sample Output

### quality_report.csv (row for a product page)
```
url                              | depth | status | url_category | url_value | seo_score | crawl_recommendation
/products/wireless-headphones    |   1   |  200   | product_page |   high    |    95     | INCLUDE — high value URL
/page/2                          |   1   |  200   | pagination   |   low     |    10     | EXCLUDE — low value URL
/products/broken-item-404        |   2   |  404   | product_page |   high    |     0     | REMOVE — broken/redirect
```

### summary_report.json (key fields)
```json
{
  "total_pages_crawled": 15,
  "url_quality_distribution": { "high": 7, "medium": 2, "low": 6 },
  "crawl_recommendations": {
    "INCLUDE_high_value": 7,
    "EXCLUDE_low_value": 6,
    "REMOVE_broken": 1,
    "REVIEW_manual": 1
  },
  "seo_health": {
    "avg_seo_score": 53.7,
    "pages_below_50": 7,
    "pages_above_80": 5
  }
}
```

---

## Future Improvements

- Add `robots.txt` parser to respect crawl exclusion rules
- Async fetching with `aiohttp` for concurrent crawling
- Store results in SQLite/PostgreSQL for multi-run trend analysis
- Add a dashboard UI to visualize crawl results
- Support for sitemap.xml parsing as seed input

---

## Author

**Yash Shukla** — [LinkedIn](https://www.linkedin.com/in/yashshukla2508/) | [GitHub](https://github.com/YashShukla007)
