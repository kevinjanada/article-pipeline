"""
Step: Categorize sources from full articles.

Reads all full articles, categorizes them dynamically using URL patterns and LLM,
and produces sources.json with categorized sources.
"""

import json
from pathlib import Path
from typing import List, Dict
from llm import call_llm, load_prompt


def categorize_sources(topic: str, topic_dir: Path) -> Dict[str, List[Dict]]:
  """
  Categorize source articles from full_articles directory.

  Args:
    topic: Article topic/keyword
    topic_dir: Path to topic output directory containing full_articles/

  Returns:
    Dict mapping category names to lists of article dicts
  """
  full_articles_dir = topic_dir / "full_articles"

  if not full_articles_dir.exists():
    raise FileNotFoundError(f"full_articles directory not found: {full_articles_dir}")

  # Read all article files
  articles = _load_articles(full_articles_dir)
  print(f"  Loaded {len(articles)} articles for categorization")

  # Categorize each article
  categorized = _categorize_articles(topic, articles)
  print(f"  Categorized into {len(categorized)} groups")

  return categorized


def _load_articles(articles_dir: Path) -> List[Dict]:
  """Load all article markdown files from directory."""
  articles = []

  for md_file in sorted(articles_dir.glob("*.md")):
    content = md_file.read_text(encoding="utf-8")

    # Parse frontmatter and content
    lines = content.split("\n")
    metadata = {}
    body_lines = []
    in_frontmatter = False
    frontmatter_done = False

    for line in lines:
      if line.strip() == "---" and not frontmatter_done:
        if not in_frontmatter:
          in_frontmatter = True
        else:
          frontmatter_done = True
          in_frontmatter = False
        continue

      if in_frontmatter:
        if ":" in line:
          key, value = line.split(":", 1)
          metadata[key.strip()] = value.strip()
      else:
        body_lines.append(line)

    articles.append({
      "filename": md_file.name,
      "title": metadata.get("title", md_file.stem),
      "url": metadata.get("url", ""),
      "content": "\n".join(body_lines).strip(),
    })

  return articles


def _categorize_articles(topic: str, articles: List[Dict]) -> Dict[str, List[Dict]]:
  """Categorize articles dynamically using LLM with URL-based pre-filtering."""
  system_prompt = load_prompt("categorize")

  # Process articles in small batches to categorize
  categories = {
    "forum_discussions": [],
    "expert_reviews": [],
    "technical_guides": [],
    "product_pages": [],
    "comparison_articles": [],
    "other": []
  }

  for idx, article in enumerate(articles, 1):
    print(f"    Categorizing {idx}/{len(articles)}: {article['title'][:60]}...")

    # Step 1: URL-based pre-filtering (strong signals)
    url = article.get('url', '').lower()
    prefiltered_category = _get_category_from_url(url)

    if prefiltered_category:
      print(f"      [URL match] -> {prefiltered_category}")
      categories[prefiltered_category].append(article)
      continue

    # Step 2: LLM-based categorization for ambiguous cases
    user_prompt = f"""Article Title: {article['title']}

Article URL: {article['url']}

Categorize this article into exactly one of these categories:
- forum_discussions (community discussions, Reddit, forums)
- expert_reviews (professional reviews, buying guides)
- technical_guides (how-to, educational)
- product_pages (manufacturer specs, retail)
- comparison_articles (comparisons, rankings)
- other

Respond with ONLY the category name, nothing else."""

    try:
      # Try with 500 tokens first
      raw_response = call_llm(
        step="categorize_sources",
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        temperature=0.3,
        max_tokens=500,
      ).strip()

      # Retry with more tokens if empty
      if not raw_response:
        print(f"      [LLM] Empty response, retrying with more tokens...")
        raw_response = call_llm(
          step="categorize_sources",
          system_prompt=system_prompt,
          user_prompt=user_prompt,
          temperature=0.3,
          max_tokens=1000,
        ).strip()

      print(f"      [LLM raw] -> '{raw_response[:100]}...' " if len(raw_response) > 100 else f"      [LLM raw] -> '{raw_response}'")

      # Parse and normalize the response
      category = _parse_category_response(raw_response)
      print(f"      [Parsed] -> {category}")

      # Log if we used LLM (not URL match) for pattern improvement
      if not raw_response:
        print(f"      [!] WARNING: Empty LLM response for URL: {url}")
        print(f"          Consider adding URL pattern for this domain")

      categories[category].append(article)

    except Exception as e:
      print(f"    [!] Categorization failed for {article['filename']}: {e}")
      categories["other"].append(article)

  # Remove empty categories and print summary
  result = {k: v for k, v in categories.items() if v}
  print(f"\n  Categorization Summary:")
  for cat, items in result.items():
    print(f"    - {cat}: {len(items)} articles")

  return result


def _get_category_from_url(url: str) -> str | None:
  """Get category based on URL patterns. Returns None if ambiguous."""
  url_lower = url.lower()

  # Forum discussions - expanded patterns
  forum_patterns = [
    'reddit.com', 'redd.it',
    'tennis-warehouse.com', 'tt.tennis-warehouse.com',
    'talktennis', 'stringforum.net',  # Tennis Warehouse forums
    'r/tennis', 'r/10s',  # Reddit tennis subreddits
    'quora.com',  # Q&A sites
    'forum', 'forums', 'community',
    'threads',
  ]
  for pattern in forum_patterns:
    if pattern in url_lower:
      return "forum_discussions"

  # Product pages (manufacturers)
  manufacturer_patterns = [
    'wilson.com', 'babolat.com', 'head.com', 'yonex.com',
    'princetennis.com', 'tecnifibre.com',
    'luxilon.com', 'volkl.com', 'dunlop.com',
    'gamma.com', 'solinco.com',
  ]
  for pattern in manufacturer_patterns:
    if pattern in url_lower:
      return "product_pages"

  # Expert reviews - expanded
  review_patterns = [
    'tennisnerd.net', 'prostrung.com',
    'racketstringlab.com', 'stringforum.net',
    'tenniswarehouse.com', 'midwestsports.com',
    'perfect-tennis.com', 'tenniscompanion.org',
    'tennisexpress.com', 'doittennis.com',
  ]
  for pattern in review_patterns:
    if pattern in url_lower:
      return "expert_reviews"

  # Technical guides - remove problematic generic patterns
  # Only match specific educational domains
  guide_patterns = [
    'coachesinfo.com', 'itf.tennis',
  ]
  for pattern in guide_patterns:
    if pattern in url_lower:
      return "technical_guides"

  # Comparison articles - remove generic patterns like "best", "top"
  # Only match specific comparison indicators
  comparison_patterns = [
    'vs-', 'vs.', 'versus',
    'compare-', 'comparison-',
  ]
  for pattern in comparison_patterns:
    if pattern in url_lower:
      return "comparison_articles"

  # Social media (doesn't fit other categories)
  social_patterns = [
    'instagram.com', 'youtube.com', 'youtu.be',
    'tiktok.com', 'twitter.com', 'x.com',
    'facebook.com', 'fb.watch',
  ]
  for pattern in social_patterns:
    if pattern in url_lower:
      return "other"

  return None


def _parse_category_response(response: str) -> str:
  """Parse LLM response to extract valid category name."""
  valid_categories = {
    "forum_discussions", "expert_reviews", "technical_guides",
    "product_pages", "comparison_articles", "other"
  }

  # Clean up the response
  category = response.lower().strip()

  # Remove quotes
  category = category.strip('"\'')

  # Remove bullet points or dashes at start
  category = category.lstrip('-*• ')

  # Replace spaces and hyphens with underscores
  category = category.replace(" ", "_").replace("-", "_")

  # Check if it's a valid category
  if category in valid_categories:
    return category

  # Try to extract category from longer text
  # e.g., "This article is a forum_discussion" -> "forum_discussions"
  for valid_cat in valid_categories:
    if valid_cat in category or valid_cat.replace("_", " ") in category:
      return valid_cat

  # Default to other
  return "other"


def build_sources_data(categorized: Dict) -> Dict:
  """Build sources.json structure from categorized articles."""
  sources_data = {
    "total_sources": sum(len(articles) for articles in categorized.values()),
    "categories": {}
  }

  for category, articles in categorized.items():
    sources_data["categories"][category] = [
      {
        "title": a["title"],
        "url": a["url"],
        "filename": a["filename"]
      }
      for a in articles
    ]

  return sources_data
