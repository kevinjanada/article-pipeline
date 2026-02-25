"""
Step 2: Search the web and scrape page content.

Uses DuckDuckGo for search, primp for HTTP (TLS-fingerprint impersonation),
and Trafilatura for content extraction. Falls back to DuckDuckGo snippet text
when a page can't be scraped.
"""

import signal
import primp
import trafilatura
from ddgs import DDGS
from config import SEARCH_RESULTS_PER_QUERY, MAX_SCRAPE_PER_QUERY, MAX_CONTENT_CHARS

# Shared HTTP client with browser impersonation (same lib ddgs uses)
_http = primp.Client(impersonate="random", follow_redirects=True, timeout=10)

# Per-URL timeout (seconds) — kills hung connections that ignore the client timeout
_FETCH_TIMEOUT = 10


class _TimeoutError(Exception):
  pass


def _timeout_handler(signum, frame):
  raise _TimeoutError()


def search_and_scrape(queries: list[str]) -> list[dict]:
  """
  For each query, search DuckDuckGo and scrape the top results.

  Args:
    queries: List of search query strings.

  Returns:
    List of dicts with keys: query, url, title, content
    Deduplicated by URL.
  """
  seen_urls = set()
  results = []

  for query in queries:
    try:
      search_results = DDGS().text(query, max_results=SEARCH_RESULTS_PER_QUERY)
    except Exception as e:
      print(f"  [!] Search failed for '{query}': {e}")
      continue

    count = 0
    for result in search_results:
      if count >= MAX_SCRAPE_PER_QUERY:
        break

      url = result.get("href", "")
      title = result.get("title", "")
      snippet = result.get("body", "")

      if not url or url in seen_urls:
        continue

      seen_urls.add(url)
      content = _fetch_content(url, snippet)

      if content:
        results.append({
          "query": query,
          "url": url,
          "title": title,
          "content": content,
        })
        count += 1

  return results


def _fetch_content(url: str, fallback: str) -> str:
  """Fetch page content, falling back to snippet text on failure."""
  # Set a hard timeout for this specific fetch
  old_handler = signal.signal(signal.SIGALRM, _timeout_handler)
  signal.alarm(_FETCH_TIMEOUT)

  try:
    resp = _http.get(url)
    resp.raise_for_status()
  except Exception as e:
    signal.alarm(0)
    signal.signal(signal.SIGALRM, old_handler)
    print(f"  [!] HTTP error for {url}: {e}")
    return fallback[:MAX_CONTENT_CHARS]

  signal.alarm(0)
  signal.signal(signal.SIGALRM, old_handler)

  # Extract readable content
  try:
    text = trafilatura.extract(resp.text, include_comments=False, include_tables=False)
    if text and len(text.strip()) > 100:
      return text.strip()[:MAX_CONTENT_CHARS]
  except Exception as e:
    print(f"  [!] Extraction failed for {url}: {e}")

  # Fallback to snippet
  return fallback[:MAX_CONTENT_CHARS]