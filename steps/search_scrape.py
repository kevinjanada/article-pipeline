"""
Step 2: Search the web and scrape page content.

Uses SearXNG for search, curl_cffi/Playwright for fetching,
and Trafilatura for content extraction. Falls back to SearXNG snippet text
when a page can't be scraped.

Also saves full articles as individual .md files for later synthesis.
"""

import json
import re
from pathlib import Path
from typing import Optional

# Video/social media platforms to skip (we only want text content)
VIDEO_PLATFORMS = [
    'instagram.com', 'youtube.com', 'youtu.be',
    'tiktok.com', 'twitter.com', 'x.com',
    'facebook.com', 'fb.watch', 'vimeo.com',
    'dailymotion.com', 'twitch.tv', 'linkedin.com',
    'pinterest.com',
]

try:
    from curl_cffi import requests as curl_requests
    CURL_CFFI_AVAILABLE = True
except ImportError:
    CURL_CFFI_AVAILABLE = False
    import requests as curl_requests

from config import (
    SEARXNG_HOST,
    SEARCH_RESULTS_PER_QUERY,
    MAX_SCRAPE_PER_QUERY,
    MAX_CONTENT_CHARS
)

# Import our fallback HTTP client
from steps.http_client import fetch_with_fallback


def slugify(text: str) -> str:
  """Convert text to URL-friendly slug."""
  slug = text.lower().strip()
  slug = re.sub(r"[^\w\s-]", "", slug)
  slug = re.sub(r"[\s_]+", "-", slug)
  slug = re.sub(r"-+", "-", slug)
  return slug[:80]


def _is_video_url(url: str) -> bool:
  """Check if URL is from a video/social media platform."""
  url_lower = url.lower()
  return any(platform in url_lower for platform in VIDEO_PLATFORMS)


def search_searxng(query: str, max_results: int = 5) -> list[dict]:
  """
  Search using SearXNG instance.

  Args:
    query: Search query string
    max_results: Maximum number of results to return

  Returns:
    List of dicts with keys: url, title, content (snippet), score
  """
  try:
    search_url = f"{SEARXNG_HOST}/search"
    params = {
      "q": query,
      "format": "json",
      "language": "en",
    }

    resp = curl_requests.get(search_url, params=params, timeout=15)
    resp.raise_for_status()
    data = json.loads(resp.text)

    results = []
    for result in data.get("results", [])[:max_results]:
      results.append({
        "url": result.get("url", ""),
        "title": result.get("title", ""),
        "content": result.get("content", ""),  # Snippet
        "score": result.get("score", 0),
        "engine": result.get("engine", ""),
      })

    return results

  except Exception as e:
    print(f"  [!] SearXNG search failed for '{query}': {e}")
    return []


def search_and_scrape(queries: list[str], output_dir: Path | None = None) -> list[dict]:
  """
  For each query, search SearXNG and scrape the top results.

  Args:
    queries: List of search query strings.
    output_dir: Optional directory to save full articles as .md files.

  Returns:
    List of dicts with keys: query, url, title, content, score, file_path (if saved)
    Deduplicated by URL.
  """
  seen_urls = set()
  results = []

  # Create full_articles directory if output_dir provided
  if output_dir:
    full_articles_dir = output_dir / "full_articles"
    full_articles_dir.mkdir(parents=True, exist_ok=True)
  else:
    full_articles_dir = None

  for query in queries:
    search_results = search_searxng(query, max_results=SEARCH_RESULTS_PER_QUERY)

    if not search_results:
      continue

    count = 0
    for result in search_results:
      if count >= MAX_SCRAPE_PER_QUERY:
        break

      url = result.get("url", "")
      title = result.get("title", "")
      snippet = result.get("content", "")
      score = result.get("score", 0)

      if not url or url in seen_urls:
        continue

      # Skip video/social media platforms - we only want text content
      if _is_video_url(url):
        print(f"  [SKIP] Video/social platform: {url[:50]}...")
        continue

      seen_urls.add(url)
      
      # Use fallback HTTP client (curl_cffi → Playwright → snippet)
      content = fetch_with_fallback(url, snippet)

      if content:
        # Truncate if too long
        if len(content) > MAX_CONTENT_CHARS:
          content = content[:MAX_CONTENT_CHARS]

        result_dict = {
          "query": query,
          "url": url,
          "title": title,
          "content": content,
          "score": score,
        }

        # Save full article to disk if output_dir provided
        if full_articles_dir and title and output_dir:
          file_path = _save_article(full_articles_dir, title, url, content)
          result_dict["file_path"] = str(file_path.relative_to(output_dir))

        results.append(result_dict)
        count += 1

  return results


def _save_article(output_dir: Path, title: str, url: str, content: str) -> Path:
  """Save article content as a markdown file."""
  # Create filename from slugified title
  filename = slugify(title) + ".md"
  file_path = output_dir / filename

  # Handle duplicates by appending number
  counter = 1
  original_path = file_path
  while file_path.exists():
    stem = original_path.stem
    file_path = output_dir / f"{stem}-{counter}.md"
    counter += 1

  # Write markdown content with frontmatter
  import datetime
  markdown_content = f"""---
title: {title}
url: {url}
scraped_at: {datetime.datetime.now().isoformat()}
---

{content}
"""

  file_path.write_text(markdown_content, encoding="utf-8")
  return file_path
