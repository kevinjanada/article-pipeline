# Article Content Pipeline

Automated SEO affiliate content pipeline for tennis gear articles. Takes a keyword/topic and produces a publishable, SEO-optimized article through automated research, synthesis, outlining, and drafting.

📖 **For detailed technical specifications, see [SPEC.md](SPEC.md)**

## Quick Overview

The pipeline runs research → categorization → synthesis → writing:

| Step | What it does |
|------|-------------|
| 1. Research queries | Generates 8-10 search queries from your topic |
| 2. Search & scrape | Searches SearXNG, fetches full articles with curl_cffi/Playwright |
| 3. Categorize sources | Categorizes sources by type (forum, expert, guide, etc.) |
| 4. Synthesize notes | Synthesizes cross-source insights into structured notes |
| 5. Outline | Creates an SEO-optimized article outline |
| 6. Draft | Writes the full article with YAML frontmatter |
| 7. Polish | Polishes the draft for publication |

After the outline is generated, the pipeline **pauses** for your review before drafting.

## Prerequisites

- Python 3.11+ (managed via pyenv)
- API keys configured in `.env` (see Setup)
- SearXNG instance running at `http://192.168.18.230:8888`

## Setup

```bash
cd /Users/kevin/projects/article-pipeline
source .venv/bin/activate
```

### 1. Configure environment

```bash
cp .env.example .env
```

Edit `.env` and add your API keys:

```
OPENROUTER_API_KEY=sk-or-v1-your-key-here
OPENCODE_API_KEY=your-opencode-key
```

### 2. Install dependencies

```bash
pip install -e .
pip install curl_cffi playwright
playwright install chromium
```

> **Note:** `curl_cffi` and `playwright` need to be installed in the venv for the search/scrape step to work properly.

## Usage

### Full pipeline

```bash
python pipeline.py "best tennis strings for topspin 2025"
```

This runs all steps. After the outline is generated, it pauses for your review. You can:
- Press **Enter** or type **y** to continue to drafting
- Type **n** to stop (resume later with `--step draft`)
- Type **edit** to manually edit the outline file first

### Skip the outline pause

```bash
python pipeline.py --no-pause "best tennis strings for topspin 2025"
```

### Run a single step

```bash
# Generate queries
python pipeline.py --step research_queries "best tennis strings for topspin 2025"

# Search and scrape (requires queries.json from previous step)
python pipeline.py --step search_scrape --topic-dir output/best-tennis-strings-for-topspin-2025

# Categorize sources (requires full_articles/ from previous step)
python pipeline.py --step categorize_sources --topic-dir output/best-tennis-strings-for-topspin-2025

# Synthesize notes (requires sources.json from previous step)
python pipeline.py --step synthesize_notes --topic-dir output/best-tennis-strings-for-topspin-2025

# Generate outline
python pipeline.py --step outline --topic-dir output/best-tennis-strings-for-topspin-2025

# Write draft
python pipeline.py --step draft --topic-dir output/best-tennis-strings-for-topspin-2025

# Polish
python pipeline.py --step polish --topic-dir output/best-tennis-strings-for-topspin-2025
```

### Test with the research pack tester

```bash
# Test all research steps (steps 1-4)
python test_research_pack.py "best tennis strings for spin"

# Test individual research steps
python test_research_pack.py --step research_queries "best tennis strings for spin"
python test_research_pack.py --step search_scrape output/best-tennis-strings-for-spin
python test_research_pack.py --step categorize_sources output/best-tennis-strings-for-spin
python test_research_pack.py --step synthesize_notes output/best-tennis-strings-for-spin
```

## Output

Each run creates a subdirectory under `output/` named after your topic. Example:

```
output/best-tennis-strings-for-spin/
├── queries.json              # Generated search queries
├── scraped.json              # Search results metadata
├── full_articles/            # Individual .md files (one per source)
│   ├── article-001.md
│   ├── article-002.md
│   └── ...
├── sources.json              # Categorized source index
├── notes.md                  # Structured research synthesis
├── outline.md                # Article outline (for review)
├── article.md                # Draft article
└── article_polished.md       # Final polished article
```

See [SPEC.md](SPEC.md) for the complete output structure and file descriptions.

## Configuration

Model configuration lives in `config.py`. See [SPEC.md](SPEC.md) for:
- LLM profile configuration
- Search settings (SearXNG host, result limits)
- Step-to-model mappings

## Documentation

- **[SPEC.md](SPEC.md)** - Detailed technical specification, architecture, and current implementation status
- **[pipeline_specs/1_research_pack_IMPLEMENTED.md](pipeline_specs/1_research_pack_IMPLEMENTED.md)** - Research pack implementation details

## Project Structure

```
.
├── pipeline.py              # Main entry point
├── config.py                # Configuration and LLM profiles
├── steps/                   # Pipeline step implementations
│   ├── research_queries.py
│   ├── search_scrape.py
│   ├── categorize_sources.py
│   ├── synthesize_notes.py
│   ├── outline.py
│   ├── draft.py
│   └── polish.py
├── prompts/                 # LLM prompts
├── output/                  # Pipeline outputs (gitignored)
└── SPEC.md                  # Technical specification
```
