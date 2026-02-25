# Article Content Pipeline

Takes a tennis keyword/topic and produces a publishable, SEO-optimized article through automated research, summarization, outlining, and drafting.

## How it works

The pipeline runs 5 steps in sequence:

| Step | What it does | LLM |
|------|-------------|-----|
| 1. Research queries | Generates 8-10 search queries from your topic | Grok 4.1 Fast (OpenRouter) |
| 2. Search & scrape | Searches DuckDuckGo, scrapes top results with Trafilatura | — |
| 3. Summarize | Distills each scraped page into key facts | qwen2.5:14b (Ollama) |
| 4. Outline | Creates an SEO-optimized article outline | Grok 4.1 Fast (OpenRouter) |
| 5. Draft | Writes the full article with YAML frontmatter | Grok 4.1 Fast (OpenRouter) |

After step 4, the pipeline **pauses** so you can review and edit the outline before drafting.

## Prerequisites

- Python 3.11+ (managed via pyenv)
- An [OpenRouter](https://openrouter.ai/) API key
- Ollama running qwen2.5:14b at `http://192.168.18.46:11434/`

## Setup

```bash
cd /Users/kevin/projects/article-pipeline
```

### 1. Activate the virtual environment

This project uses a Python **venv** — an isolated environment where all the dependencies (openai, trafilatura, etc.) are installed. You need to activate it before running anything:

```bash
source .venv/bin/activate
```

You'll see `(.venv)` appear in your terminal prompt. This means the venv is active and the pipeline's packages are available.

To deactivate later (return to your normal shell):

```bash
deactivate
```

> **Why venv?** pyenv manages which *Python version* you use. venv manages which *packages* are installed. They work together — pyenv provided Python 3.11.10, and venv keeps this project's packages separate from everything else on your system. If you see `ModuleNotFoundError` when running the pipeline, you forgot to activate the venv.

### 2. Set your API key

```bash
cp .env.example .env
```

Edit `.env` and add your OpenRouter API key:

```
OPENROUTER_API_KEY=sk-or-v1-your-key-here
```

### 3. Install dependencies (only needed once, or after adding new packages)

```bash
pip install -e .
```

The dependencies are already installed in the existing `.venv/`, so you only need this if you're setting up fresh or something changed in `pyproject.toml`.

## Usage

### Full pipeline

```bash
python pipeline.py "best tennis strings for topspin 2025"
```

This runs all 5 steps. After the outline is generated, it pauses for your review. You can:
- Press **Enter** or type **y** to continue to drafting
- Type **n** to stop (resume later with `--step draft`)
- Type **edit** to manually edit the outline file first

### Skip the outline pause

```bash
python pipeline.py --no-pause "best tennis strings for topspin 2025"
```

### Run a single step

If a step fails or you want to re-run part of the pipeline, you can run individual steps using the output directory from a previous run:

```bash
python pipeline.py --step research_queries --topic-dir output/best-tennis-strings-for-topspin-2025
python pipeline.py --step search_scrape   --topic-dir output/best-tennis-strings-for-topspin-2025
python pipeline.py --step summarize       --topic-dir output/best-tennis-strings-for-topspin-2025
python pipeline.py --step outline         --topic-dir output/best-tennis-strings-for-topspin-2025
python pipeline.py --step draft           --topic-dir output/best-tennis-strings-for-topspin-2025
```

Each step reads its inputs from the topic directory and writes its outputs there.

## Output

Each run creates a subdirectory under `output/` named after your topic:

```
output/best-tennis-strings-for-topspin-2025/
├── topic.txt        # The original topic
├── queries.json     # Generated search queries
├── scraped.json     # Raw scraped page data
├── summaries.json   # Structured summaries
├── summaries.md     # Summaries in readable markdown
├── outline.md       # Article outline (editable before drafting)
└── article.md       # Final article with YAML frontmatter
```

## Swapping models

LLM configuration lives in `config.py`. Each step maps to a named profile, and each profile specifies a model, API endpoint, and settings. To change a model, edit the relevant profile:

```python
LLM_PROFILES = {
    "thinking": {
        "model": "x-ai/grok-4-1-fast",       # change model here
        "base_url": "https://openrouter.ai/api/v1",
        "api_key": os.getenv("OPENROUTER_API_KEY", ""),
        "temperature": 0.7,
        "max_tokens": 4096,
    },
    "summarize": {
        "model": "qwen2.5:14b",               # or here
        "base_url": "http://192.168.18.46:11434/v1",
        "api_key": "ollama",
        "temperature": 0.3,
        "max_tokens": 2048,
    },
}
```

Both OpenRouter and Ollama use OpenAI-compatible APIs, so any provider that exposes `/v1/chat/completions` will work.
