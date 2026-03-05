"""
Step: Generate an SEO-optimized article outline.

Uses the thinking LLM to create a detailed, structured outline
based on the research notes. This outline follows the "Money Article"
template for affiliate buyer-intent content.
"""

from pathlib import Path
from llm import call_llm, load_prompt
from config import PRODUCT_CATEGORIES, CATEGORY_KEYWORDS


def detect_product_category(topic: str) -> str:
  """
  Auto-detect product category from topic string.
  
  Args:
    topic: Article topic/keyword
    
  Returns:
    Category name (strings, shoes, rackets) or "general" if unknown
  """
  topic_lower = topic.lower()
  
  for category, keywords in CATEGORY_KEYWORDS.items():
    if any(keyword in topic_lower for keyword in keywords):
      return category
  
  return "general"


def get_category_schema(category: str) -> dict:
  """
  Get the schema reference for a product category.
  
  Args:
    category: Category name
    
  Returns:
    Dict with possible_columns for the category, or empty dict if not found
  """
  return PRODUCT_CATEGORIES.get(category, {})


def generate_outline(topic: str, topic_dir: Path, notes_md: str | None = None) -> str:
  """
  Generate a detailed article outline from topic and research notes.
  
  Args:
    topic: The article keyword/topic
    topic_dir: Path to topic output directory
    notes_md: Research notes content (if None, reads from topic_dir/notes.md)
    
  Returns:
    The outline as a markdown string
  """
  # Load notes if not provided
  if notes_md is None:
    notes_path = topic_dir / "notes.md"
    if not notes_path.exists():
      raise FileNotFoundError(f"notes.md not found: {notes_path}")
    notes_md = notes_path.read_text(encoding="utf-8")
  
  # Detect product category
  category = detect_product_category(topic)
  category_schema = get_category_schema(category)
  
  # Load prompts
  system_prompt = load_prompt("outline_bestof")
  
  # Build category schema info for the prompt
  schema_text = ""
  if category_schema and "possible_columns" in category_schema:
    schema_text = f"\n\n## Product Category: {category.upper()}\n\n"
    schema_text += "Available comparison columns (include only where data exists in notes):\n\n"
    for col_name, col_info in category_schema["possible_columns"].items():
      schema_text += f"- **{col_name}**: {col_info.get('description', '')}\n"
      if "examples" in col_info:
        schema_text += f"  Examples: {', '.join(col_info['examples'])}\n"
      if "scale" in col_info:
        schema_text += f"  Scale: {col_info['scale']}\n"
  
  user_prompt = f"""Topic: {topic}
Product Category: {category}

## Research Notes

{notes_md}
{schema_text}

---

Create a comprehensive SEO-optimized article outline following the structure in your instructions.

Requirements:
1. Use proper markdown H2/H3 structure
2. Map the discovered products to Quick Picks and Deep Dive sections
3. Include 8-12 FAQ questions from the research notes
4. Mark internal linking placeholders: [LINK TO: hub/pillar] or [LINK TO: related article]
5. Primary keyword must appear in title and H1
6. Include year (2026) in title for freshness
7. Target 2000-3000 words total

Output the complete outline with all sections populated from the research notes."""

  outline = call_llm(
    step="outline",
    system_prompt=system_prompt,
    user_prompt=user_prompt,
    max_tokens=8192,
  )

  return outline
