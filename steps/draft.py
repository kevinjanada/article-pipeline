"""
Step 5: Draft the full article.

Uses the thinking LLM to write a complete, publishable article
based on the approved outline and research summaries.
"""

from datetime import date
from llm import call_llm, load_prompt


def draft_article(topic: str, outline: str, summaries_md: str) -> str:
  """
  Draft a full article from the outline and research.

  Args:
  topic: The article keyword/topic.
  outline: The approved article outline (markdown).
  summaries_md: Formatted markdown of all research summaries.

  Returns:
  The complete article as a markdown string with YAML frontmatter.
  """
  system_prompt = load_prompt("draft")
  user_prompt = (
  f"Target keyword/topic: {topic}\n"
  f"Today's date: {date.today().isoformat()}\n\n"
  f"APPROVED OUTLINE:\n\n{outline}\n\n"
  f"RESEARCH SUMMARIES:\n\n{summaries_md}"
  )

  article = call_llm(
  step="draft",
  system_prompt=system_prompt,
  user_prompt=user_prompt,
  max_tokens=8192,
  )

  return article
