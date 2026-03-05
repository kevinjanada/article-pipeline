"""
Step 6: Polish the drafted article.

Uses Claude 3.5 Sonnet via OpenRouter to refine the drafted article
for better flow, clarity, and readability while preserving factual accuracy.
"""

from llm import call_llm, load_prompt


def polish_article(draft_article: str) -> str:
  """
  Polish a drafted article for publication.

  Args:
  draft_article: The drafted article content (markdown).

  Returns:
  The polished article content (markdown).
  """
  system_prompt = load_prompt("polish")
  user_prompt = f"DRAFT ARTICLE:\n\n{draft_article}"

  polished_article = call_llm(
  step="polish",
  system_prompt=system_prompt,
  user_prompt=user_prompt,
  max_tokens=8192,
  )

  return polished_article