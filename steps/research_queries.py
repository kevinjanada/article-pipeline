"""
Step 1: Generate research search queries from a topic.

Uses the thinking LLM to produce diverse, targeted search queries
that will find authoritative content for the article.
"""

import json
from datetime import datetime
from llm import call_llm, load_prompt


def _get_recent_year() -> int:
  """Get the most recent year with substantial content.

  In Jan-Feb, use previous year (content from last year).
  In Mar-Dec, use current year.
  """
  now = datetime.now()
  if now.month <= 2:
    return now.year - 1
  return now.year


def generate_queries(topic: str) -> list[str]:
  """
  Generate 8-10 search queries for researching the given topic.

  Args:
    topic: The article keyword/topic (e.g., "best tennis strings for topspin")

  Returns:
    List of search query strings.
  """
  recent_year = _get_recent_year()
  system_prompt = load_prompt("query_gen").format(current_year=recent_year)
  user_prompt = f"Topic: {topic}"

  response = call_llm(
    step="research_queries",
    system_prompt=system_prompt,
    user_prompt=user_prompt,
  )

  # Parse the JSON array from the response
  # Handle cases where the LLM wraps it in markdown code fences
  cleaned = response.strip()
  if cleaned.startswith("```"):
    # Strip markdown fences
    lines = cleaned.split("\n")
    cleaned = "\n".join(
      line for line in lines
      if not line.strip().startswith("```")
    )

  queries = json.loads(cleaned)

  if not isinstance(queries, list):
    raise ValueError(f"Expected a JSON array, got: {type(queries)}")

  return queries