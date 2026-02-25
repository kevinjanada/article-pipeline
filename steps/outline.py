"""
Step 4: Generate an SEO-optimized article outline.

Uses the thinking LLM to create a detailed, structured outline
based on the research summaries. This step pauses for human review.
"""

from llm import call_llm, load_prompt


def generate_outline(topic: str, summaries_md: str) -> str:
  """
  Generate a detailed article outline from topic and research summaries.

  Args:
  topic: The article keyword/topic.
  summaries_md: Formatted markdown of all research summaries.

  Returns:
  The outline as a markdown string.
  """
  system_prompt = load_prompt("outline")
  user_prompt = (
  f"Target keyword/topic: {topic}\n\n"
  f"Research summaries:\n\n{summaries_md}"
  )

  outline = call_llm(
  step="outline",
  system_prompt=system_prompt,
  user_prompt=user_prompt,
  max_tokens=4096,
  )

  return outline
