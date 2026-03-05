# Article Pipeline - Technical Specification

## Overview

Automated SEO affiliate content pipeline for tennis gear articles. Uses hub-and-spoke architecture targeting recreational tennis players in Indonesia.

**Current Scope:** Research Pack (Steps 1-4) + Drafting (Steps 5-7)
**Status:** 
- Steps 1-2 (research_queries, search_scrape): ✅ Tested and working
- Step 3 (categorize_sources): ✅ Working - splits categorization from synthesis
- Step 4 (synthesize_notes): ✅ Working - produces complete notes.md
- Step 5 (outline): ✅ Working - generates structured 7-section outline with placeholders
- Steps 6-7 (draft, polish): ⏳ Ready for testing

---

## Architecture

### Pipeline Flow (Current)

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  research_      │────▶│   search_       │────▶│  categorize_    │────▶│  synthesize_    │
│   queries       │     │   scrape        │     │   sources       │     │   notes         │
└─────────────────┘     └─────────────────┘     └─────────────────┘     └─────────────────┘
        │                       │                       │                       │
        ▼                       ▼                       ▼                       ▼
   queries.json          scraped.json              sources.json              notes.md
                          full_articles/                                                          
```

### Step 1: research_queries

**Purpose:** Generate 8-10 diverse search queries from topic

**Implementation:** `steps/research_queries.py`

**Input:**
- Topic string (e.g., "best tennis strings for spin")
- Prompt: `prompts/query_gen.txt`

**Output:**
- `queries.json` - Array of query objects with rationale

**Model:** Uses "thinking" profile (currently kimi-k2.5 via opencode.ai)

**Features:**
- Dynamic year injection (uses current year automatically)
- Query rationale for each generated query

---

### Step 2: search_scrape

**Purpose:** Search SearXNG and fetch full article content

**Implementation:** 
- `steps/search_scrape.py`
- `steps/http_client.py` (multi-strategy HTTP client)

**Key Features:**
- Uses SearXNG at `http://192.168.18.230:8888`
- Saves **full articles** as individual `.md` files (not just snippets)
- Multi-strategy HTTP fetching with fallback chain

**HTTP Client Strategy:**

```
Primary:    curl_cffi (75% success rate)
            ↓ (fails)
Fallback:   Playwright (handles JS-heavy sites like Reddit)
            ↓ (fails)
Final:      SearXNG snippet only
```

**Video Platform Filtering:**
Social media/video URLs are automatically skipped:
- instagram.com, youtube.com, youtu.be
- tiktok.com, twitter.com, x.com
- facebook.com, fb.watch, vimeo.com

**Output Structure:**

```
output/{article-slug}/
├── queries.json                    # From step 1
├── scraped.json                    # Metadata about each fetch
├── full_articles/                  # Individual .md files
│   ├── article-001-tennis-warehouse.md
│   ├── article-002-reddit-thread.md
│   └── ... (15-30 files typical)
└── sources.json                    # Categorized index (from step 3)
```

**Article Format:** Each .md file has YAML frontmatter:

```markdown
---
title: Article Title
url: https://example.com/article
query: original search query
rank: 1
---

[Full article content extracted by Trafilatura]
```

---

### Step 3: categorize_sources ✅

**Purpose:** Categorize source articles by type for better synthesis

**Implementation:** `steps/categorize_sources.py` (NEW - split from synthesize_notes)

**Design:**
1. Load all articles from `full_articles/`
2. **URL-based pre-filtering** - Use URL patterns to categorize without LLM call (~90% of articles)
3. **LLM categorization** for ambiguous cases only (fallback)
4. Output structured `sources.json` with categorized index

**Categories:**
- `forum_discussions` (Reddit, forums, Q&A sites)
- `expert_reviews` (professional reviews, buying guides)
- `technical_guides` (how-to, educational content)
- `product_pages` (manufacturer specs, retail)
- `comparison_articles` (head-to-head comparisons)
- `other` (fallback)

**URL Pattern Matching:**
```python
# Automatically categorized by URL patterns:
reddit.com, tt.tennis-warehouse.com → forum_discussions
wilson.com, babolat.com, yonex.com → product_pages
tennisnerd.net, prostrung.com → expert_reviews
```

**Benefits:**
- Caching: sources.json is intermediate checkpoint
- Efficiency: Retry synthesis without re-categorizing
- Inspection: Can review categories before synthesis

**Test Results:**
```
Categorization Summary:
  - forum_discussions: 8 articles (53%)
  - expert_reviews: 3 articles (20%)
  - comparison_articles: 4 articles (27%)
```

---

### Step 4: synthesize_notes ✅

**Purpose:** Synthesize cross-source insights from categorized articles

**Implementation:** `steps/synthesize_notes.py`

**Design:**
1. Read `sources.json` to get categorized article list
2. Load full article content from `full_articles/`
3. Process articles in **batches by category** (max 10 per batch)
4. Merge all insights into structured `notes.md`

**Content Truncation Settings:**
- Per-article content: **2500 chars** (reduced from 5000)
- Batch insights in merge: **3000 chars** per batch
- Max tokens for final merge: **8192** (increased from 4096)

**Output Structure:**

```markdown
# Research Notes: {topic}

## 1. REAL KEYWORDS DISCOVERED
- Primary keywords people actually search
- Secondary keywords (long-tail, questions)

## 2. TOP PRODUCTS MENTIONED (Consensus Rankings)
For each top product:
- Consensus pros/cons
- Who it's best for
- Price tier
- Specific quotes from forums

## 3. KEY CONSENSUS FINDINGS
What do most sources agree on?

## 4. COMMON DISAGREEMENTS / CAVEATS
Where do opinions differ? What are the trade-offs?

## 5. PLAYER PROFILES
- Who should use these products?
- Who should avoid them?

## 6. PRACTICAL TIPS
Specific actionable advice from sources.

## 7. FAQ QUESTIONS DISCOVERED
List 10-15 real questions from forums/discussions.

## 8. RESEARCH GAPS
What information is missing? What needs verification?
```

**Quality Indicators:**
- Specific data points (RPM numbers, gauge specs, ratings)
- Real quotes from forums showing authentic player language
- Tier system for products with consensus rankings
- FAQ questions map directly to H2 article headings

---

### Step 5: outline ✅

**Purpose:** Generate a structured article outline from research notes following the "Money Article" template

**Implementation:** `steps/outline.py`

**Key Features:**
- Auto-detects product category (strings/shoes/rackets) from topic keywords
- Uses PRODUCT_CATEGORIES schema to guide comparison table columns
- Generates structured outline with placeholders (not full draft)

**Design:**
1. Read `notes.md` for research data
2. Auto-detect product category using CATEGORY_KEYWORDS
3. Load category schema from PRODUCT_CATEGORIES
4. Generate 7-section outline with placeholders:
   - Introduction (hook, audience, disclosure placement)
   - Quick Picks (3-5 products with key stats)
   - Comparison Table (dynamic columns based on available data)
   - Deep Dive Reviews (one per Quick Pick with structure)
   - How to Choose (decision rules)
   - FAQ (10-12 questions from research)
   - Where to Buy in Indonesia

**Output Format:**
- All content uses `[bracketed placeholders]` not full prose
- Word count targets per section (total: 2,400-3,000 words)
- Internal linking placeholders: `[LINK TO: hub/pillar]`
- Research gaps marked: `[RESEARCH GAP: specific data missing]`

**Prompt Engineering:**
- Includes explicit BAD vs GOOD examples
- Forceful instruction: "NEVER write full sentences"
- Uses `[Target: X words]` for each section

**Max Tokens:** 8192 (increased from 4096 to ensure complete output)

---

## Configuration

### config.py Key Settings

```python
# Search configuration
SEARXNG_HOST = "http://192.168.18.230:8888"
SEARCH_RESULTS_PER_QUERY = 5
MAX_SCRAPE_PER_QUERY = 3
MAX_CONTENT_CHARS = 8000

# Step to Model mapping
STEP_PROFILES = {
    "research_queries": "thinking",
    "summarize": "summarize",          # Old step, unused
    "categorize_sources": "thinking",   # NEW
    "synthesize_notes": "thinking",
    "outline": "thinking",
    "draft": "thinking",
    "polish": "polish",
}

# LLM Profiles
LLM_PROFILES = {
    "thinking": {
        "model": "kimi-k2.5",
        "base_url": "https://opencode.ai/zen/go/v1",
        "api_key": os.getenv("OPENCODE_API_KEY", ""),
        "temperature": 0.7,
        "max_tokens": 4096,
    },
    # ... other profiles
}
```

---

## Dependencies

### Required (in .venv)

```bash
pip install trafilatura  # Already installed
pip install curl_cffi playwright  # Need to add
playwright install chromium
```

---

## Usage

### Test Individual Steps

```bash
# Step 1: Generate queries
python pipeline.py --step research_queries "best tennis strings for spin"

# Step 2: Search and scrape
python pipeline.py --step search_scrape --topic-dir output/best-tennis-strings-for-spin

# Step 3: Categorize sources (NEW)
python pipeline.py --step categorize_sources --topic-dir output/best-tennis-strings-for-spin

# Step 4: Synthesize notes
python pipeline.py --step synthesize_notes --topic-dir output/best-tennis-strings-for-spin
```

### Test Script

```bash
# Full research pack (steps 1-4)
python test_research_pack.py "best tennis strings for spin"

# Individual steps
python test_research_pack.py --step research_queries "best tennis strings for spin"
python test_research_pack.py --step search_scrape output/best-tennis-strings-for-spin
python test_research_pack.py --step categorize_sources output/best-tennis-strings-for-spin
python test_research_pack.py --step synthesize_notes output/best-tennis-strings-for-spin
```

---

## Output Structure

### Complete Pipeline Output

```
output/{article-slug}/
├── queries.json              # Generated search queries
├── scraped.json              # Search results metadata
├── full_articles/            # Individual .md files
│   └── *.md                  # Full content per source
├── sources.json              # Categorized source index
├── notes.md                  # Structured research synthesis
├── outline.md                # Article outline (pauses for review)
├── article.md                # Draft article
└── article_polished.md       # Final polished article
```

### File Descriptions

| File | Created By | Purpose |
|------|-----------|---------|
| `queries.json` | research_queries | Search queries with rationale |
| `scraped.json` | search_scrape | Fetch metadata (success/failure, method used) |
| `full_articles/*.md` | search_scrape | Full article content per source |
| `sources.json` | categorize_sources | Categorized index of all sources |
| `notes.md` | synthesize_notes | Structured research synthesis (8 sections) |
| `outline.md` | outline | SEO-optimized article outline |
| `article.md` | draft | Full article draft |
| `article_polished.md` | polish | Final polished version |

---

## Performance Considerations

### Category Batch Processing

Processing large category batches can take 5-10 minutes:
- Each article has 2500 characters of content (truncated)
- LLM processes up to 10 articles per batch
- Multiple batches per category if >10 articles
- Final merge combines all category insights

**Optimization Applied:**
- Reduced per-article content from 5000 to **2500 chars**
- Limited batch insights to **3000 chars** in merge step
- Increased final merge max_tokens to **8192**

---

## Key Design Decisions

| Decision | Rationale |
|----------|-----------|
| Full articles vs snippets | Better synthesis quality, preserves specific quotes |
| Batch by category | Captures consensus patterns within source types |
| curl_cffi primary | TLS fingerprint impersonation bypasses simple blocks |
| Playwright fallback | Handles JS-heavy sites (Reddit, Cloudflare) |
| Split categorize/synthesize | Caching, debugging, manual review capability |
| Individual .md files | Easy to inspect, reference, debug |
| 2500 char truncation | Balance between detail and token limits |

---

## Files Reference

| File | Purpose |
|------|---------|
| `pipeline.py` | Main entry point |
| `config.py` | Configuration and LLM profiles |
| `steps/research_queries.py` | Generate search queries |
| `steps/search_scrape.py` | Search SearXNG, fetch articles |
| `steps/http_client.py` | Multi-strategy HTTP client |
| `steps/categorize_sources.py` | Categorize sources by type |
| `steps/synthesize_notes.py` | Synthesize cross-source insights |
| `prompts/categorize.txt` | Categorization system prompt |
| `prompts/synthesize_notes.txt` | Synthesis system prompt |
| `prompts/query_gen.txt` | Query generation prompt |
| `test_research_pack.py` | Testing script |
