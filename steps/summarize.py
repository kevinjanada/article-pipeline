"""
Step 3: Summarize scraped research pages.

Uses the local Ollama model to distill each scraped page into
a concise, fact-focused summary relevant to the article topic.
"""

from llm import call_llm, load_prompt


def summarize_pages(topic: str, scraped_pages: list[dict]) -> list[dict]:
  """
  Summarize each scraped page, filtering out irrelevant content.

  Args:
    topic: The article topic/keyword.
    scraped_pages: List of dicts with keys: query, url, title, content

  Returns:
    List of dicts with keys: url, title, summary
    (pages deemed irrelevant are excluded)
  """
  system_prompt = load_prompt("summarize")
  summaries = []

  for page in scraped_pages:
    user_prompt = (
      f"Article topic: {topic}\n\n"
      f"Source URL: {page['url']}\n"
      f"Page title: {page['title']}\n\n"
      f"Page content:\n{page['content']}"
    )

    try:
      summary = call_llm(
        step="summarize",
        system_prompt=system_prompt,
        user_prompt=user_prompt,
      )
    except Exception as e:
      print(f"  [!] Summarization failed for {page['url']}: {e}")
      continue

    # Skip pages the LLM deemed irrelevant
    if summary.strip().upper() == "NOT_RELEVANT":
      continue

    summaries.append({
      "url": page["url"],
      "title": page["title"],
      "summary": summary.strip(),
    })

  return summaries


def format_summaries_markdown(summaries: list[dict]) -> str:
  """Convert summaries to a markdown string for the LLM."""
  parts = []
  for summary in summaries:
    parts.append(f"### {summary['title']}\n")
    parts.append(f"Source: {summary['url']}\n")
    parts.append(summary["summary"])
    parts.append("")  # blank line
  return "\n".join(parts)