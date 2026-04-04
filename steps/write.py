"""
Step 6: Write the final article.

Uses the thinking LLM to write a complete, publishable article
based on the approved outline and research notes.
"""

from datetime import date
from llm import call_llm, load_prompt, load_skill


def write_article(topic: str, outline: str, notes_md: str) -> str:
  """
  Write a complete, publishable article from the outline and research.

  Args:
  topic: The article keyword/topic.
  outline: The approved article outline (markdown).
  notes_md: Structured research notes from synthesize_notes step.

  Returns:
  The complete article as a markdown string with YAML frontmatter.
  """
  base_prompt = load_prompt("write")
  skill_prompt = load_skill("article-writing")

  system_prompt = f"{base_prompt}\n\n---\n\nWRITING GUIDELINES:\n\n{skill_prompt}"

  user_prompt = (
  f"Target keyword/topic: {topic}\n"
  f"Today's date: {date.today().isoformat()}\n\n"
  f"APPROVED OUTLINE:\n\n{outline}\n\n"
  f"RESEARCH NOTES:\n\n{notes_md}"
  )

  article = call_llm(
  step="write",
  system_prompt=system_prompt,
  user_prompt=user_prompt,
  max_tokens=8192,
  )

  return article
