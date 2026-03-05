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
  # "thinking": {
  #   "model": "x-ai/grok-4.1-fast",
  #   "base_url": "https://openrouter.ai/api/v1",
  #   "api_key": os.getenv("OPENROUTER_API_KEY", ""),
  #   "temperature": 0.7,
  #   "max_tokens": 4096,
  # },
  "thinking": {
    "model": "kimi-k2.5",
    "base_url": "https://opencode.ai/zen/go/v1",
    "api_key": os.getenv("OPENCODE_API_KEY", ""),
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
  # Used for: polishing drafts with Claude 3.5 Sonnet
  "polish": {
    "model": "anthropic/claude-3.5-sonnet",
    "base_url": "https://openrouter.ai/api/v1",
    "api_key": os.getenv("OPENROUTER_API_KEY", ""),
    "temperature": 0.4,
    "max_tokens": 8192,
  },
}

# ---------------------------------------------------------------------------
# Search & scrape settings
# ---------------------------------------------------------------------------
SEARXNG_HOST = os.getenv("SEARXNG_HOST", "http://192.168.18.230:8888")
SEARCH_RESULTS_PER_QUERY = 5   # Results to fetch per query
MAX_SCRAPE_PER_QUERY = 3       # Pages to actually scrape per query
MAX_CONTENT_CHARS = 8000       # Truncate scraped page content to this length

# ---------------------------------------------------------------------------
# Product category schemas for outline generation
# Defines valid columns and attributes per product type
# ---------------------------------------------------------------------------
PRODUCT_CATEGORIES = {
  "strings": {
    "possible_columns": {
      "Type": {"description": "String material type", "examples": ["Polyester", "Multifilament", "Natural Gut", "Synthetic Gut"]},
      "Gauge": {"description": "String thickness", "examples": ["16g (1.30mm)", "17g (1.25mm)", "18g (1.20mm)"]},
      "Shape": {"description": "String cross-section", "examples": ["Round", "Shaped (Hex/Oct/Square)", "Rough/Textured"]},
      "Spin": {"description": "Spin generation capability", "scale": "1-10"},
      "Comfort": {"description": "Arm-friendliness", "scale": "1-10"},
      "Control": {"description": "Precision and predictability", "scale": "1-10"},
      "Power": {"description": "Energy return", "scale": "1-10"},
      "Durability": {"description": "String lifespan", "examples": ["10-20 hours", "20-40 hours", "40+ hours"]},
      "Tension Holding": {"description": "How well it maintains tension", "scale": "1-10"},
      "Price Tier": {"description": "Cost category", "examples": ["Budget ($)", "Mid-range ($$)", "Premium ($$$)"]},
      "Best For": {"description": "Player type or playing style", "examples": ["Aggressive baseliners", "Arm pain prone", "Beginners"]}
    }
  },
  "shoes": {
    "possible_columns": {
      "Court Type": {"description": "Surface compatibility", "examples": ["Hard court", "Clay", "All court", "Grass"]},
      "Cushioning": {"description": "Impact absorption", "scale": "1-10"},
      "Stability": {"description": "Lateral support", "scale": "1-10"},
      "Durability": {"description": "Outsole lifespan", "examples": ["6 months", "1 year", "2+ years"]},
      "Fit": {"description": "Width and sizing notes", "examples": ["Narrow", "Standard", "Wide", "Extra Wide"]},
      "Weight": {"description": "Shoe weight feel", "examples": ["Lightweight", "Midweight", "Heavy/Stable"]},
      "Break-in": {"description": "Time to comfort", "examples": ["None", "Few hours", "1-2 weeks"]},
      "Price Tier": {"description": "Cost category", "examples": ["Budget ($)", "Mid-range ($$)", "Premium ($$$)"]},
      "Best For": {"description": "Player type or foot type", "examples": ["Wide feet", "Narrow feet", "Plantar fasciitis"]}
    }
  },
  "rackets": {
    "possible_columns": {
      "Head Size": {"description": "String bed area", "examples": ["95-98 sq in", "100 sq in", "102-105 sq in", "107+ sq in"]},
      "Weight": {"description": "Strung weight", "examples": ["< 10 oz", "10-11 oz", "11-12 oz", "> 12 oz"]},
      "Balance": {"description": "Weight distribution", "examples": ["Head light", "Even", "Head heavy"]},
      "Stiffness": {"description": "Frame rigidity (RA)", "examples": ["Flexible (< 62)", "Medium (62-67)", "Stiff (> 67)"]},
      "Power": {"description": "Energy return", "scale": "1-10"},
      "Control": {"description": "Precision", "scale": "1-10"},
      "Spin": {"description": "Spin potential", "scale": "1-10"},
      "Comfort": {"description": "Arm-friendliness", "scale": "1-10"},
      "Maneuverability": {"description": "Ease of swing", "scale": "1-10"},
      "Price Tier": {"description": "Cost category", "examples": ["Budget ($)", "Mid-range ($$)", "Premium ($$$)"]},
      "Best For": {"description": "Player type or skill level", "examples": ["Beginners", "Intermediate", "Advanced", "Seniors"]}
    }
  }
}

# Keywords for auto-detecting product category from topic
CATEGORY_KEYWORDS = {
  "strings": ["string", "strings", "poly", "polyester", "multifilament", "gut", "hybrid", "gauge", "tension"],
  "shoes": ["shoe", "shoes", "footwear", "sneaker", "sneakers", "court shoe"],
  "rackets": ["racket", "rackets", "racquet", "racquets", "frame", "frames"]
}

# ---------------------------------------------------------------------------
# Step → profile mapping (makes it trivial to reassign steps to different LLMs)
# ---------------------------------------------------------------------------
STEP_PROFILES = {
  "research_queries": "thinking",
  "summarize": "summarize",
  "categorize_sources": "thinking",
  "synthesize_notes": "thinking",
  "outline": "thinking",
  "draft": "thinking",
  "polish": "polish",
}
