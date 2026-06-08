"""
mock_run.py — Simulates a realistic crawl of an e-commerce site
for portfolio demonstration when live crawling isn't available.
Produces the same output files as crawler.py.
"""

import json, csv, os
from datetime import datetime

os.makedirs("reports", exist_ok=True)

MOCK_RESULTS = [
    {
        "url": "https://example-store.com/",
        "depth": 0, "status_code": 200, "response_ms": 312.4,
        "url_category": "homepage", "url_value": "medium",
        "crawl_recommendation": "REVIEW — manual evaluation needed",
        "title": "Example Store — Best Products Online",
        "meta_description": "Shop the best products online at Example Store. Free shipping on orders over $50.",
        "h1_count": 1, "h1_text": "Welcome to Example Store",
        "has_canonical": True, "has_og_tags": True, "has_json_ld": True,
        "seo_score": 85, "seo_issues": "None",
        "word_count": 820, "image_count": 12, "alt_coverage_pct": 100.0,
        "h2_count": 4, "h3_count": 6, "content_score": 100,
        "content_issues": "None", "internal_links_found": 47, "external_links_found": 3,
    },
    {
        "url": "https://example-store.com/products/wireless-headphones",
        "depth": 1, "status_code": 200, "response_ms": 278.1,
        "url_category": "product_page", "url_value": "high",
        "crawl_recommendation": "INCLUDE — high value URL",
        "title": "Wireless Headphones — Premium Audio",
        "meta_description": "Experience crystal clear audio with our premium wireless headphones. 40hr battery life.",
        "h1_count": 1, "h1_text": "Wireless Headphones Pro X",
        "has_canonical": True, "has_og_tags": True, "has_json_ld": True,
        "seo_score": 95, "seo_issues": "None",
        "word_count": 1240, "image_count": 8, "alt_coverage_pct": 100.0,
        "h2_count": 5, "h3_count": 3, "content_score": 100,
        "content_issues": "None", "internal_links_found": 18, "external_links_found": 0,
    },
    {
        "url": "https://example-store.com/blog/top-10-gadgets-2025",
        "depth": 1, "status_code": 200, "response_ms": 341.0,
        "url_category": "article_blog", "url_value": "high",
        "crawl_recommendation": "INCLUDE — high value URL",
        "title": "Top 10 Gadgets of 2025",
        "meta_description": "Our editors picked the best tech gadgets of 2025. Discover must-have devices this year.",
        "h1_count": 1, "h1_text": "Top 10 Gadgets of 2025",
        "has_canonical": True, "has_og_tags": True, "has_json_ld": False,
        "seo_score": 75, "seo_issues": "Missing structured data (JSON-LD)",
        "word_count": 2100, "image_count": 10, "alt_coverage_pct": 90.0,
        "h2_count": 10, "h3_count": 5, "content_score": 100,
        "content_issues": "None", "internal_links_found": 22, "external_links_found": 5,
    },
    {
        "url": "https://example-store.com/page/2",
        "depth": 1, "status_code": 200, "response_ms": 195.3,
        "url_category": "pagination", "url_value": "low",
        "crawl_recommendation": "EXCLUDE — low value URL",
        "title": "Products — Page 2",
        "meta_description": "",
        "h1_count": 0, "h1_text": "",
        "has_canonical": False, "has_og_tags": False, "has_json_ld": False,
        "seo_score": 10, "seo_issues": "Missing meta description | Missing H1 tag | Missing canonical tag | Missing Open Graph tags",
        "word_count": 180, "image_count": 6, "alt_coverage_pct": 33.3,
        "h2_count": 0, "h3_count": 0, "content_score": 0,
        "content_issues": "Very thin content: 180 words | Poor image alt coverage: 33.3% | No H2 headings found",
        "internal_links_found": 12, "external_links_found": 0,
    },
    {
        "url": "https://example-store.com/tag/electronics",
        "depth": 1, "status_code": 200, "response_ms": 210.7,
        "url_category": "tag_category", "url_value": "low",
        "crawl_recommendation": "EXCLUDE — low value URL",
        "title": "Electronics Tag",
        "meta_description": "",
        "h1_count": 1, "h1_text": "Electronics",
        "has_canonical": False, "has_og_tags": False, "has_json_ld": False,
        "seo_score": 25, "seo_issues": "Missing meta description | Missing canonical tag | Missing Open Graph tags",
        "word_count": 95, "image_count": 4, "alt_coverage_pct": 50.0,
        "h2_count": 0, "h3_count": 0, "content_score": 0,
        "content_issues": "Very thin content: 95 words | Poor image alt coverage: 50.0% | No H2 headings found",
        "internal_links_found": 8, "external_links_found": 0,
    },
    {
        "url": "https://example-store.com/login",
        "depth": 1, "status_code": 200, "response_ms": 145.2,
        "url_category": "login_auth", "url_value": "low",
        "crawl_recommendation": "EXCLUDE — low value URL",
        "title": "Login — Example Store",
        "meta_description": "Login to your account.",
        "h1_count": 1, "h1_text": "Sign In",
        "has_canonical": False, "has_og_tags": False, "has_json_ld": False,
        "seo_score": 30, "seo_issues": "Missing canonical tag | Missing Open Graph tags",
        "word_count": 60, "image_count": 1, "alt_coverage_pct": 100.0,
        "h2_count": 0, "h3_count": 0, "content_score": 0,
        "content_issues": "Very thin content: 60 words | No H2 headings found",
        "internal_links_found": 3, "external_links_found": 0,
    },
    {
        "url": "https://example-store.com/about",
        "depth": 1, "status_code": 200, "response_ms": 198.5,
        "url_category": "about_contact", "url_value": "high",
        "crawl_recommendation": "INCLUDE — high value URL",
        "title": "About Us — Example Store",
        "meta_description": "Learn about Example Store's mission, team, and commitment to quality products.",
        "h1_count": 1, "h1_text": "About Example Store",
        "has_canonical": True, "has_og_tags": True, "has_json_ld": False,
        "seo_score": 70, "seo_issues": "Missing structured data (JSON-LD)",
        "word_count": 650, "image_count": 5, "alt_coverage_pct": 100.0,
        "h2_count": 3, "h3_count": 2, "content_score": 100,
        "content_issues": "None", "internal_links_found": 10, "external_links_found": 2,
    },
    {
        "url": "https://example-store.com/products/laptop?utm_source=google&utm_medium=cpc",
        "depth": 2, "status_code": 200, "response_ms": 289.3,
        "url_category": "session_tracking", "url_value": "low",
        "crawl_recommendation": "EXCLUDE — low value URL",
        "title": "Laptop Pro 15 — Example Store",
        "meta_description": "Buy the Laptop Pro 15 with i9 processor, 32GB RAM, and 1TB SSD.",
        "h1_count": 1, "h1_text": "Laptop Pro 15",
        "has_canonical": True, "has_og_tags": True, "has_json_ld": True,
        "seo_score": 60, "seo_issues": "URL contains tracking parameters (UTM) — canonical should point to clean URL",
        "word_count": 980, "image_count": 7, "alt_coverage_pct": 85.7,
        "h2_count": 4, "h3_count": 2, "content_score": 70,
        "content_issues": "Image alt coverage only 85.7%",
        "internal_links_found": 15, "external_links_found": 1,
    },
    {
        "url": "https://example-store.com/docs/user-guide",
        "depth": 2, "status_code": 200, "response_ms": 224.6,
        "url_category": "documentation", "url_value": "high",
        "crawl_recommendation": "INCLUDE — high value URL",
        "title": "User Guide — Example Store Help",
        "meta_description": "Complete user guide for Example Store. Learn how to place orders, track shipments, and manage returns.",
        "h1_count": 1, "h1_text": "User Guide",
        "has_canonical": True, "has_og_tags": False, "has_json_ld": False,
        "seo_score": 55, "seo_issues": "Missing Open Graph tags | Missing structured data (JSON-LD)",
        "word_count": 3200, "image_count": 15, "alt_coverage_pct": 93.3,
        "h2_count": 12, "h3_count": 8, "content_score": 100,
        "content_issues": "None", "internal_links_found": 30, "external_links_found": 2,
    },
    {
        "url": "https://example-store.com/archive/2023/01",
        "depth": 2, "status_code": 200, "response_ms": 167.4,
        "url_category": "archive_date", "url_value": "low",
        "crawl_recommendation": "EXCLUDE — low value URL",
        "title": "January 2023 Archive",
        "meta_description": "",
        "h1_count": 1, "h1_text": "January 2023",
        "has_canonical": False, "has_og_tags": False, "has_json_ld": False,
        "seo_score": 15, "seo_issues": "Missing meta description | Missing canonical tag | Missing Open Graph tags",
        "word_count": 120, "image_count": 2, "alt_coverage_pct": 50.0,
        "h2_count": 0, "h3_count": 0, "content_score": 0,
        "content_issues": "Very thin content: 120 words | Poor image alt coverage: 50.0% | No H2 headings found",
        "internal_links_found": 5, "external_links_found": 0,
    },
    {
        "url": "https://example-store.com/contact",
        "depth": 1, "status_code": 200, "response_ms": 178.9,
        "url_category": "about_contact", "url_value": "high",
        "crawl_recommendation": "INCLUDE — high value URL",
        "title": "Contact Us — Example Store",
        "meta_description": "Get in touch with Example Store support team. Available 24/7 via chat, email, or phone.",
        "h1_count": 1, "h1_text": "Contact Us",
        "has_canonical": True, "has_og_tags": True, "has_json_ld": True,
        "seo_score": 90, "seo_issues": "None",
        "word_count": 420, "image_count": 2, "alt_coverage_pct": 100.0,
        "h2_count": 3, "h3_count": 1, "content_score": 55,
        "content_issues": "Thin content: 420 words (recommended 600+)",
        "internal_links_found": 8, "external_links_found": 1,
    },
    {
        "url": "https://example-store.com/products/broken-item-404",
        "depth": 2, "status_code": 404, "response_ms": 98.2,
        "url_category": "product_page", "url_value": "high",
        "crawl_recommendation": "REMOVE — broken/redirect",
        "title": "", "meta_description": "",
        "h1_count": 0, "h1_text": "",
        "has_canonical": False, "has_og_tags": False, "has_json_ld": False,
        "seo_score": 0, "seo_issues": "404 — Page not found",
        "word_count": 0, "image_count": 0, "alt_coverage_pct": 0,
        "h2_count": 0, "h3_count": 0, "content_score": 0,
        "content_issues": "Page returned 404",
        "internal_links_found": 0, "external_links_found": 0,
    },
    {
        "url": "https://example-store.com/blog/seo-tips-2025",
        "depth": 2, "status_code": 200, "response_ms": 315.7,
        "url_category": "article_blog", "url_value": "high",
        "crawl_recommendation": "INCLUDE — high value URL",
        "title": "10 SEO Tips for 2025 That Actually Work",
        "meta_description": "Boost your search rankings with these proven SEO strategies for 2025. Expert tips from our editorial team.",
        "h1_count": 1, "h1_text": "10 SEO Tips for 2025",
        "has_canonical": True, "has_og_tags": True, "has_json_ld": True,
        "seo_score": 100, "seo_issues": "None",
        "word_count": 2800, "image_count": 8, "alt_coverage_pct": 100.0,
        "h2_count": 10, "h3_count": 4, "content_score": 100,
        "content_issues": "None", "internal_links_found": 25, "external_links_found": 6,
    },
    {
        "url": "https://example-store.com/feed/rss",
        "depth": 2, "status_code": 200, "response_ms": 112.3,
        "url_category": "feed_xml", "url_value": "low",
        "crawl_recommendation": "EXCLUDE — low value URL",
        "title": "", "meta_description": "",
        "h1_count": 0, "h1_text": "",
        "has_canonical": False, "has_og_tags": False, "has_json_ld": False,
        "seo_score": 0, "seo_issues": "RSS/XML feed — not indexable HTML content",
        "word_count": 0, "image_count": 0, "alt_coverage_pct": 0,
        "h2_count": 0, "h3_count": 0, "content_score": 0,
        "content_issues": "Non-HTML content",
        "internal_links_found": 0, "external_links_found": 0,
    },
    {
        "url": "https://example-store.com/products/smartphone-x",
        "depth": 1, "status_code": 200, "response_ms": 301.5,
        "url_category": "product_page", "url_value": "high",
        "crawl_recommendation": "INCLUDE — high value URL",
        "title": "Smartphone X — Example Store",
        "meta_description": "Buy the all-new Smartphone X with 108MP camera and 5000mAh battery.",
        "h1_count": 1, "h1_text": "Smartphone X 2025",
        "has_canonical": True, "has_og_tags": True, "has_json_ld": True,
        "seo_score": 95, "seo_issues": "None",
        "word_count": 1100, "image_count": 10, "alt_coverage_pct": 100.0,
        "h2_count": 5, "h3_count": 4, "content_score": 100,
        "content_issues": "None", "internal_links_found": 20, "external_links_found": 0,
    },
]


def generate_report(results, output_dir="reports"):
    # CSV
    fieldnames = list(results[0].keys())
    csv_path = f"{output_dir}/quality_report.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    # JSON Summary
    total = len(results)
    by_value = {"high": 0, "medium": 0, "low": 0}
    by_category = {}
    seo_scores, content_scores = [], []
    broken, excluded, included, review = 0, 0, 0, 0

    for r in results:
        v = r.get("url_value", "medium")
        by_value[v] = by_value.get(v, 0) + 1
        cat = r.get("url_category", "uncategorized")
        by_category[cat] = by_category.get(cat, 0) + 1
        rec = r.get("crawl_recommendation", "")
        if "REMOVE"  in rec: broken   += 1
        elif "EXCLUDE" in rec: excluded += 1
        elif "INCLUDE" in rec: included += 1
        else: review += 1
        if isinstance(r.get("seo_score"), (int, float)):
            seo_scores.append(r["seo_score"])
        if isinstance(r.get("content_score"), (int, float)):
            content_scores.append(r["content_score"])

    summary = {
        "crawl_metadata": {
            "seed_url": "https://example-store.com/",
            "timestamp": datetime.now().isoformat(),
            "total_pages_crawled": total,
            "algorithm": "BFS (Breadth-First Search)",
        },
        "url_quality_distribution": by_value,
        "url_category_breakdown": dict(sorted(by_category.items(), key=lambda x: -x[1])),
        "crawl_recommendations": {
            "INCLUDE_high_value": included,
            "EXCLUDE_low_value": excluded,
            "REMOVE_broken": broken,
            "REVIEW_manual": review,
        },
        "seo_health": {
            "avg_seo_score": round(sum(seo_scores)/len(seo_scores), 1),
            "pages_below_50": sum(1 for s in seo_scores if s < 50),
            "pages_above_80": sum(1 for s in seo_scores if s >= 80),
        },
        "content_health": {
            "avg_content_score": round(sum(content_scores)/len(content_scores), 1),
            "thin_content_pages": sum(1 for r in results if isinstance(r.get("word_count"), int) and r["word_count"] < 300),
        },
        "regex_rules_fired": {
            "pagination": sum(1 for r in results if r["url_category"] == "pagination"),
            "session_tracking": sum(1 for r in results if r["url_category"] == "session_tracking"),
            "tag_category": sum(1 for r in results if r["url_category"] == "tag_category"),
            "feed_xml": sum(1 for r in results if r["url_category"] == "feed_xml"),
            "archive_date": sum(1 for r in results if r["url_category"] == "archive_date"),
            "login_auth": sum(1 for r in results if r["url_category"] == "login_auth"),
            "product_page": sum(1 for r in results if r["url_category"] == "product_page"),
            "article_blog": sum(1 for r in results if r["url_category"] == "article_blog"),
            "about_contact": sum(1 for r in results if r["url_category"] == "about_contact"),
            "documentation": sum(1 for r in results if r["url_category"] == "documentation"),
            "homepage": sum(1 for r in results if r["url_category"] == "homepage"),
        },
        "top_seo_issues": [
            {"url": r["url"], "issue": r["seo_issues"]}
            for r in results if r["seo_issues"] not in ("None", "")
        ][:8],
    }

    json_path = f"{output_dir}/summary_report.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("\n" + "═"*62)
    print("   WebQualityCrawler — CRAWL SUMMARY REPORT")
    print("═"*62)
    print(f"   Total pages crawled      : {total}")
    print(f"   High-value URLs (INCLUDE): {included}")
    print(f"   Low-value  URLs (EXCLUDE): {excluded}")
    print(f"   Broken URLs   (REMOVE)   : {broken}")
    print(f"   Manual review needed     : {review}")
    print(f"   Avg SEO score            : {summary['seo_health']['avg_seo_score']} / 100")
    print(f"   Pages with SEO score >80 : {summary['seo_health']['pages_above_80']}")
    print(f"   Thin content pages       : {summary['content_health']['thin_content_pages']}")
    print(f"   Avg content score        : {summary['content_health']['avg_content_score']} / 100")
    print(f"   Reports saved to         : {output_dir}/")
    print("═"*62 + "\n")
    print("   URL Category Breakdown:")
    for cat, count in summary["url_category_breakdown"].items():
        bar = "█" * count
        print(f"     {cat:<20} {bar} ({count})")
    print()


generate_report(MOCK_RESULTS)
print("quality_report.csv and summary_report.json generated successfully.")
