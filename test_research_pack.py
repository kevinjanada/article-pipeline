#!/usr/bin/env python3
"""
Test script for research pack steps.

Usage:
  # Test full research pack
  python test_research_pack.py "best tennis strings for spin"

  # Test individual steps
  python test_research_pack.py --step research_queries "best tennis strings for spin"
  python test_research_pack.py --step search_scrape output/best-tennis-strings-for-spin
  python test_research_pack.py --step synthesize_notes output/best-tennis-strings-for-spin

  # Skip summarization (default behavior now)
  python test_research_pack.py --skip-summarize "best tennis strings for spin"
"""

import argparse
import json
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from steps.research_queries import generate_queries
from steps.search_scrape import search_and_scrape
from steps.synthesize_notes import synthesize_notes


def slugify(text: str) -> str:
  """Convert topic to URL-friendly slug."""
  import re
  slug = text.lower().strip()
  slug = re.sub(r"[^\w\s-]", "", slug)
  slug = re.sub(r"[\s_]+", "-", slug)
  slug = re.sub(r"-+", "-", slug)
  return slug[:80]


def main():
  parser = argparse.ArgumentParser(description="Test Research Pack Steps")
  parser.add_argument("topic", help="Article topic or path to existing output dir")
  parser.add_argument("--step", choices=["research_queries", "search_scrape", "synthesize_notes", "all"], default="all")
  parser.add_argument("--output-dir", type=Path, default=Path("output"), help="Base output directory")

  args = parser.parse_args()

  # Determine if topic is a path or actual topic
  topic_path = Path(args.topic)
  if topic_path.exists() and topic_path.is_dir():
    # It's an existing directory
    topic_dir = topic_path
    topic = topic_dir.name.replace("-", " ")
    print(f"Using existing directory: {topic_dir}")
    print(f"Topic: {topic}")
  else:
    # It's a topic string
    topic = args.topic
    slug = slugify(topic)
    topic_dir = args.output_dir / slug
    topic_dir.mkdir(parents=True, exist_ok=True)
    print(f"Topic: {topic}")
    print(f"Output directory: {topic_dir}")

  steps_to_run = [args.step] if args.step != "all" else ["research_queries", "search_scrape", "synthesize_notes"]

  for step in steps_to_run:
    print(f"\n{'='*60}")
    print(f"Running step: {step}")
    print('='*60)

    if step == "research_queries":
      print(f"\nGenerating queries for: {topic}")
      queries = generate_queries(topic)
      print(f"Generated {len(queries)} queries:")
      for i, q in enumerate(queries, 1):
        print(f"  {i}. {q}")

      # Save queries
      queries_file = topic_dir / "queries.json"
      with open(queries_file, 'w') as f:
        json.dump(queries, f, indent=2)
      print(f"\nSaved queries to: {queries_file}")

    elif step == "search_scrape":
      queries_file = topic_dir / "queries.json"
      if not queries_file.exists():
        print(f"Error: {queries_file} not found. Run research_queries first.")
        sys.exit(1)

      with open(queries_file) as f:
        queries = json.load(f)

      print(f"\nSearching and scraping {len(queries)} queries...")
      print(f"Full articles will be saved to: {topic_dir / 'full_articles'}")

      scraped = search_and_scrape(queries, output_dir=topic_dir)

      # Save scraped data
      scraped_file = topic_dir / "scraped.json"
      with open(scraped_file, 'w') as f:
        json.dump(scraped, f, indent=2)

      print(f"\nScraped {len(scraped)} pages")
      print(f"Saved scraped data to: {scraped_file}")
      print(f"\nFull articles saved:")
      for item in scraped[:5]:  # Show first 5
        file_path = item.get('file_path', 'N/A')
        print(f"  - {item['title'][:60]}... -> {file_path}")
      if len(scraped) > 5:
        print(f"  ... and {len(scraped) - 5} more")

    elif step == "synthesize_notes":
      full_articles_dir = topic_dir / "full_articles"
      if not full_articles_dir.exists():
        print(f"Error: {full_articles_dir} not found. Run search_scrape first.")
        sys.exit(1)

      print(f"\nSynthesizing notes from articles in: {full_articles_dir}")
      print("This will:")
      print("  1. Categorize articles by type (forum, expert, guide, etc.)")
      print("  2. Process each category batch")
      print("  3. Merge insights into structured notes")
      print("\nProcessing... (this may take a few minutes)")

      try:
        notes_md, sources_data = synthesize_notes(topic, topic_dir)

        # Save notes
        notes_file = topic_dir / "notes.md"
        with open(notes_file, 'w') as f:
          f.write(notes_md)

        # Save sources data
        sources_file = topic_dir / "sources.json"
        with open(sources_file, 'w') as f:
          json.dump(sources_data, f, indent=2)

        print(f"\n✓ Synthesis complete!")
        print(f"  Notes saved to: {notes_file}")
        print(f"  Sources data saved to: {sources_file}")
        print(f"\nCategories found:")
        for category, articles in sources_data['categories'].items():
          print(f"  - {category}: {len(articles)} articles")

        # Show preview of notes
        print(f"\n{'='*60}")
        print("NOTES PREVIEW (first 1000 chars):")
        print('='*60)
        print(notes_md[:1000])
        print("...")

      except Exception as e:
        print(f"\n✗ Error during synthesis: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

  print(f"\n{'='*60}")
  print("Research pack test complete!")
  print('='*60)
  print(f"Output directory: {topic_dir}")
  print(f"\nFiles created:")
  for f in sorted(topic_dir.glob("*")):
    if f.is_file():
      print(f"  - {f.name}")
    elif f.is_dir():
      print(f"  - {f.name}/ ({len(list(f.glob('*')))} files)")


if __name__ == "__main__":
  main()
