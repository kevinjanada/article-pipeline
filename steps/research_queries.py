"""
Step 1: Generate research search queries from a topic.

Uses the thinking LLM to produce diverse, targeted search queries
that will find authoritative content for the article.
"""

import json
from llm import call_llm, load_prompt


def generate_queries(topic: str) -> list[str]:
  """
  Generate 8-10 search queries for researching the given topic.

  Args:
    topic: The article keyword/topic (e.g., "best tennis strings for topspin 2025")

  Returns:
    List of search query strings.
  """
  system_prompt = load_prompt("query_gen")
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