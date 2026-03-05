#!/usr/bin/env python3
"""
Article Content Pipeline — main CLI entry point.

Usage:
  # Full pipeline (pauses after outline for review)
  python pipeline.py "best tennis strings for topspin 2025"

  # Run from a specific step (using existing output directory)
  python pipeline.py --step search_scrape --topic-dir output/best-tennis-strings-for-topspin-2025
  python pipeline.py --step outline --topic-dir output/best-tennis-strings-for-topspin-2025
  python pipeline.py --step draft --topic-dir output/best-tennis-strings-for-topspin-2025
  python pipeline.py --step polish --topic-dir output/best-tennis-strings-for-topspin-2025

  # Skip the outline review pause
  python pipeline.py --no-pause "best tennis strings for topspin 2025"
"""

import argparse
import json
import re
import sys
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

from config import OUTPUT_DIR
from steps.research_queries import generate_queries
from steps.search_scrape import search_and_scrape
from steps.summarize import summarize_pages, format_summaries_markdown
from steps.categorize_sources import categorize_sources, build_sources_data
from steps.synthesize_notes import synthesize_notes
from steps.outline import generate_outline
from steps.draft import draft_article
from steps.polish import polish_article

console = Console()


def slugify(text: str) -> str:
  """Convert a topic string into a URL-friendly directory name."""
  slug = text.lower().strip()
  slug = re.sub(r"[^\w\s-]", "", slug)
  slug = re.sub(r"[\s_]+", "-", slug)
  slug = re.sub(r"-+", "-", slug)
  return slug[:80]


def get_topic_dir(topic: str) -> Path:
  """Create and return the output directory for a topic."""
  slug = slugify(topic)
  topic_dir = OUTPUT_DIR / slug
  topic_dir.mkdir(parents=True, exist_ok=True)
  return topic_dir


def save_file(path: Path, content: str) -> None:
  """Save content to a file, creating parent directories if needed."""
  path.parent.mkdir(parents=True, exist_ok=True)
  path.write_text(content, encoding="utf-8")


def load_file(path: Path) -> str:
  """Load content from a file."""
  return path.read_text(encoding="utf-8")


def run_step(step_name: str, topic: str, topic_dir: Path, no_pause: bool = False) -> None:
  """Run a single pipeline step and save its output."""
  console.print(f"\n[bold cyan]Step: {step_name}[/bold cyan]")

  if step_name == "research_queries":
    queries = generate_queries(topic)
    save_file(topic_dir / "queries.json", json.dumps(queries, indent=2))
    console.print(f"  Generated {len(queries)} research queries")

  elif step_name == "search_scrape":
    queries = json.loads(load_file(topic_dir / "queries.json"))
    scraped = search_and_scrape(queries, output_dir=topic_dir)
    save_file(topic_dir / "scraped.json", json.dumps(scraped, indent=2))
    console.print(f"  Scraped {len(scraped)} pages")

  elif step_name == "summarize":
    scraped = json.loads(load_file(topic_dir / "scraped.json"))
    summaries = summarize_pages(topic, scraped)
    save_file(topic_dir / "summaries.json", json.dumps(summaries, indent=2))
    summaries_md = format_summaries_markdown(summaries)
    save_file(topic_dir / "summaries.md", summaries_md)
    console.print(f"  Summarized {len(summaries)} relevant pages")

  elif step_name == "categorize_sources":
    categorized = categorize_sources(topic, topic_dir)
    sources_data = build_sources_data(categorized)
    save_file(topic_dir / "sources.json", json.dumps(sources_data, indent=2))
    console.print(f"  Categorized {sources_data['total_sources']} sources into {len(sources_data['categories'])} categories")

  elif step_name == "synthesize_notes":
    notes_md = synthesize_notes(topic, topic_dir)
    save_file(topic_dir / "notes.md", notes_md)
    console.print("  Synthesized research notes")

  elif step_name == "outline":
    outline = generate_outline(topic, topic_dir)
    save_file(topic_dir / "outline.md", outline)
    console.print("  Generated article outline")

    # Pause for human review unless --no-pause was passed
    if not no_pause:
      console.print("\n[bold yellow]Please review and edit the outline if needed:[/bold yellow]")
      console.print(f"  {topic_dir / 'outline.md'}")
      input("Press Enter when ready to continue...")

  elif step_name == "draft":
    summaries_md = load_file(topic_dir / "summaries.md")
    outline = load_file(topic_dir / "outline.md")
    article = draft_article(topic, outline, summaries_md)
    save_file(topic_dir / "article.md", article)
    console.print("  Drafted complete article")

  elif step_name == "polish":
    draft_content = load_file(topic_dir / "article.md")
    polished_article = polish_article(draft_content)
    save_file(topic_dir / "article_polished.md", polished_article)
    console.print("  Polished article for publication")

  else:
    raise ValueError(f"Unknown step: {step_name}")


def main() -> None:
  parser = argparse.ArgumentParser(description="Article Content Pipeline")
  parser.add_argument("topic", nargs="?", help="Article topic/keyword")
  parser.add_argument("--step", choices=["research_queries", "search_scrape", "categorize_sources", "synthesize_notes", "outline", "draft", "polish"])
  parser.add_argument("--topic-dir", type=Path, help="Existing topic directory to resume from")
  parser.add_argument("--no-pause", action="store_true", help="Skip the outline review pause")
  parser.add_argument("--type", choices=["bestof", "comparison", "pillar", "brand"], default="bestof", help="Article type for outline generation (default: bestof)")

  args = parser.parse_args()

  # Handle --no-pause flag
  no_pause = args.no_pause

  # Validate arguments
  if not args.topic and not args.topic_dir:
    parser.error("Must provide either a topic or --topic-dir")

  if args.topic_dir and not args.step:
    parser.error("Must specify --step when using --topic-dir")

  # Determine topic and directory
  if args.topic_dir:
    topic_dir = args.topic_dir
    topic = topic_dir.name.replace("-", " ")
  else:
    topic = args.topic
    topic_dir = get_topic_dir(topic)

  console.print(Panel.fit(f"[bold]Article Pipeline:[/bold] {topic}", border_style="blue"))

  # Determine which steps to run
  steps = ["research_queries", "search_scrape", "categorize_sources", "synthesize_notes", "outline", "draft", "polish"]
  if args.step:
    start_idx = steps.index(args.step)
    steps = steps[start_idx:]

  # Run the pipeline
  with Progress(
    SpinnerColumn(),
    TextColumn("[progress.description]{task.description}"),
    console=console,
  ) as progress:
    task = progress.add_task("Running pipeline...", total=len(steps))

    for step in steps:
      run_step(step, topic, topic_dir, no_pause)
      progress.advance(task)

  console.print(f"\n[bold green]✓ Pipeline complete![/bold green]")
  console.print(f"Output directory: {topic_dir}")


if __name__ == "__main__":
  main()
