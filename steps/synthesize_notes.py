"""
Step: Synthesize categorized notes from full article content.

Reads sources.json and full_articles/, processes by category batches,
and produces structured notes.md.
"""

import json
from pathlib import Path
from typing import List, Dict
from llm import call_llm, load_prompt


def synthesize_notes(topic: str, topic_dir: Path) -> str:
  """
  Synthesize research notes from full article files.

  Args:
    topic: Article topic/keyword
    topic_dir: Path to topic output directory containing full_articles/ and sources.json

  Returns:
    notes_markdown: str
  """
  full_articles_dir = topic_dir / "full_articles"
  sources_file = topic_dir / "sources.json"

  if not full_articles_dir.exists():
    raise FileNotFoundError(f"full_articles directory not found: {full_articles_dir}")

  if not sources_file.exists():
    raise FileNotFoundError(f"sources.json not found: {sources_file}. Run categorize_sources step first.")

  # Load categorized sources
  with open(sources_file, 'r', encoding='utf-8') as f:
    sources_data = json.load(f)

  # Load all article files organized by category
  categorized = _load_categorized_articles(full_articles_dir, sources_data)
  print(f"  Loaded articles for synthesis across {len(categorized)} categories")

  # Process each category batch
  category_insights = {}
  for category, category_articles in categorized.items():
    print(f"  Processing category '{category}' ({len(category_articles)} articles)...")
    insights = _process_category_batch(topic, category, category_articles)
    category_insights[category] = insights

  # Merge all insights into final structured notes
  print("  Merging category insights into final notes...")
  notes_md = _merge_insights(topic, category_insights)

  return notes_md


def _load_categorized_articles(full_articles_dir: Path, sources_data: Dict) -> Dict[str, List[Dict]]:
  """Load articles organized by category from sources.json structure."""
  categorized = {}

  for category, articles in sources_data.get("categories", {}).items():
    categorized[category] = []

    for article_info in articles:
      filename = article_info.get("filename")
      md_file = full_articles_dir / filename

      if not md_file.exists():
        print(f"    [!] Warning: Article file not found: {filename}")
        continue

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

      categorized[category].append({
        "filename": filename,
        "title": article_info.get("title", metadata.get("title", md_file.stem)),
        "url": article_info.get("url", metadata.get("url", "")),
        "content": "\n".join(body_lines).strip(),
      })

  return categorized


def _process_category_batch(topic: str, category: str, articles: List[Dict]) -> Dict:
  """Process a batch of articles from the same category."""
  system_prompt = load_prompt("synthesize_notes")

  # If too many articles, split into sub-batches
  MAX_ARTICLES_PER_BATCH = 10
  if len(articles) > MAX_ARTICLES_PER_BATCH:
    sub_batches = [articles[i:i + MAX_ARTICLES_PER_BATCH]
                   for i in range(0, len(articles), MAX_ARTICLES_PER_BATCH)]
  else:
    sub_batches = [articles]

  all_insights = []

  for batch_idx, batch in enumerate(sub_batches):
    # Build content for this batch
    articles_text = ""
    for idx, article in enumerate(batch, 1):
      articles_text += f"\n\n{'='*60}\n"
      articles_text += f"ARTICLE {idx}: {article['title']}\n"
      articles_text += f"URL: {article['url']}\n"
      articles_text += f"{'='*60}\n\n"
      articles_text += article['content'][:2500]  # Limit per article

    user_prompt = f"""Topic: {topic}
Category: {category}
Number of articles in this batch: {len(batch)}
Batch number: {batch_idx + 1} of {len(sub_batches)}

{articles_text}

Extract the following from these {category} articles. Be thorough and capture specific details, quotes, and data points:

1. **Products Mentioned**: List each product with:
   - How many times it was mentioned
   - Consensus pros/cons across sources
   - Specific quotes about performance
   - Price points if mentioned

2. **Key Findings**: What are the main takeaways or consensus opinions?

3. **Disagreements/Controversies**: Where do sources disagree? What are the caveats?

4. **Real Keywords/Phrases**: What specific terms, questions, or phrases appear repeatedly?

5. **FAQ Questions**: Extract 5-10 questions that these articles answer.

6. **Practical Tips**: Specific actionable advice mentioned.

7. **Player Profiles**: Who is this for/not for (if discussed)?

Respond in structured markdown format."""

    try:
      insights_text = call_llm(
        step="synthesize_notes",
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        temperature=0.4,
        max_tokens=4096,
      )

      all_insights.append({
        "batch": batch_idx + 1,
        "articles": [a['title'] for a in batch],
        "insights": insights_text
      })

    except Exception as e:
      print(f"    [!] Batch processing failed: {e}")

  return {
    "category": category,
    "total_articles": len(articles),
    "batches": len(sub_batches),
    "insights": all_insights
  }


def _merge_insights(topic: str, category_insights: Dict) -> str:
  """Merge all category insights into final structured notes."""
  system_prompt = load_prompt("synthesize_notes")

  # Build summary of all category insights
  insights_summary = ""
  for category, data in category_insights.items():
    insights_summary += f"\n\n## CATEGORY: {category.upper()}\n"
    insights_summary += f"Articles processed: {data['total_articles']}\n\n"

    for batch_data in data['insights']:
      insights_summary += f"\n### Batch {batch_data['batch']}\n"
      insights_summary += f"Sources: {', '.join(batch_data['articles'][:3])}{'...' if len(batch_data['articles']) > 3 else ''}\n\n"
      insights_summary += batch_data['insights'][:3000]  # Limit batch insights
      insights_summary += "\n\n---\n"

  user_prompt = f"""Topic: {topic}

You have analyzed research from multiple categories. Now synthesize everything into a final structured research notes document.

{insights_summary}

Create a comprehensive research notes document with these sections:

# Research Notes: {topic}

## 1. REAL KEYWORDS DISCOVERED
- Primary keywords people actually search
- Secondary keywords (long-tail, questions)

## 2. TOP PRODUCTS MENTIONED (Consensus Rankings)
For each top product:
- Consensus pros/cons
- Who it's best for
- Price tier
- Specific quotes from forums

## 3. KEY CONSENSUS FINDINGS
What do most sources agree on?

## 4. COMMON DISAGREEMENTS / CAVEATS
Where do opinions differ? What are the trade-offs?

## 5. PLAYER PROFILES
- Who should use these products?
- Who should avoid them?

## 6. PRACTICAL TIPS
Specific actionable advice from sources.

## 7. FAQ QUESTIONS DISCOVERED
List 10-15 real questions from forums/discussions.

## 8. RESEARCH GAPS
What information is missing? What needs verification?

Write in a practical, direct tone suitable for article research. Include specific details, numbers, and quotes where available."""

  final_notes = call_llm(
    step="synthesize_notes",
    system_prompt=system_prompt,
    user_prompt=user_prompt,
    temperature=0.5,
    max_tokens=8192,
  )

  return final_notes
