"""
Configuration for the article content pipeline.

LLM profiles are easy to swap — just change the model/provider for any role.
Both OpenRouter and Ollama expose OpenAI-compatible APIs, so the same client works for both.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ---------------------------------------------------------------------------
# Project paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).parent
PROMPTS_DIR = PROJECT_ROOT / "prompts"
OUTPUT_DIR = PROJECT_ROOT / "output"

# ---------------------------------------------------------------------------
# LLM profiles — each pipeline step references a profile by name.
# To swap models, just edit the dict below.
# ---------------------------------------------------------------------------
LLM_PROFILES = {
  # Used for: research query generation, outline, article drafting
  "thinking": {
  "model": "x-ai/grok-4.1-fast",
  "base_url": "https://openrouter.ai/api/v1",
  "api_key": os.getenv("OPENROUTER_API_KEY", ""),
  "temperature": 0.7,
  "max_tokens": 4096,
  },
  # Used for: summarizing scraped research pages
  "summarize": {
  "model": "qwen2.5:14b-instruct-q4_K_M",
  "base_url": "http://192.168.18.46:11434/v1",
  "api_key": "ollama",  # Ollama requires a non-empty string but ignores it
  "temperature": 0.3,
  "max_tokens": 2048,
  },
}

# ---------------------------------------------------------------------------
# Search & scrape settings
# ---------------------------------------------------------------------------
SEARCH_RESULTS_PER_QUERY = 5   # DuckDuckGo results to fetch per query
MAX_SCRAPE_PER_QUERY = 3       # Pages to actually scrape per query
MAX_CONTENT_CHARS = 8000       # Truncate scraped page content to this length

# ---------------------------------------------------------------------------
# Step → profile mapping (makes it trivial to reassign steps to different LLMs)
# ---------------------------------------------------------------------------
STEP_PROFILES = {
  "research_queries": "thinking",
  "summarize": "summarize",
  "outline": "thinking",
  "draft": "thinking",
}
