# Input:
A topic cluster containing 10 Article Ideas

# Output:
10 Articles

# Process Steps:

## 1. Defined information architecture and link rules
<!-- TODO:
      - How to automate?: LLM / Script
-->
### Hub and Spoke 
Hub -> 1 pillar article is the hub
Spokes -> 7 articles
Decision/Funnel -> 2 articles

Example:
#1 Best Tennis Strings (pillar) = hub
Spokes: #2 multi, #3 spin, #6 control, #7 poly, #8 comfort, #9 hybrid, #4 value
Decision/funnel pages: #5 comparison, #10 Solinco brand

#### Link Rules
Every spoke links up to Pillar (#1).
Pillar links down to every spoke with "best for X" jump links.
#5 (Synthetic gut vs multi) should link to: #2 (multi), #4 (value), and a short section inside #1.
#10 (Solinco) should link to: #3 (spin) and #7 (poly) and optionally #1.


## 2. Publication Order (Fastest Money First)
Highest buyer intent + quickest to write + supports others
<!-- TODO:
      - How to automate?: LLM / Script
-->
Example:
#3 Spin (strong demand + easiest "best of" format)
#7 Poly (product-type page; supports Spin + Hybrid)
#2 Multifilament (comfort/power segment)
#9 Hybrid (bridges pages + long-tail)
#1 Pillar (write after 2–4 exist so it can link to real pages)
#8 Comfort (trust/arm pain audience; high conversion)
#4 Value (captures "good" buyers)
#5 Comparison (decision page that funnels)
#10 Solinco (brand-intent money page)
#6 Control (often overlaps; do when you can differentiate)

## 3. Standardize a repeatable "article spec"

**See [WRITING_GUIDELINES.md](WRITING_GUIDELINES.md) Section 5** for the complete article structure template and required elements.

For each topic, generate a one-page spec (by Grok orchestrator) with:
- Primary keyword + 8–15 secondary keywords
- Search intent statement ("buyer", "comparison", "type page")
- **Outline:** See WRITING_GUIDELINES.md Section 5.2 for recommended H2/H3 structure
- Product buckets (e.g., "best overall", "best budget", "best for beginners")
- **Required elements:** FAQ, tension/gauge guidance, who-should-buy section, disclosure (detailed specs in WRITING_GUIDELINES.md)

This should make every draft be predictable and easier to polish.

It should be optimized for SEO/conversion.


## 4) Build the research pack per article (SearXNG + scraping)
<!-- TODO:
    - setup SearXNG (already running on t430)
    - Script to hit SearXNG
    - Summarization via LLM
    - Are these bullet points repeatable across different products?
-->
Before drafting, collect a research pack:
Top ~10–15 URLs from SearXNG (plus 2–3 forum threads + 1–2 video/transcript sources)
Extract clean text, then local-Ollama summarize into bullets:

**See [WRITING_GUIDELINES.md](WRITING_GUIDELINES.md) Section 4.3** for required synthesis outputs:
- Consensus pros/cons
- Common consensus and disagreements/caveats
- "Who it's for" player profiles
- Tradeoffs and alternatives

Store as /data/research/<slug>/sources.json + notes.md.


## 5) Create a product "fact table" and stop hallucinations
For strings, the #1 failure mode is invented specs.
Make a simple canonical dataset (even a JSON file) per product:
String type, shape, gauge options, stiffness/feel notes, typical durability, price band, who it's for
Then in prompts: "Only use facts from the dataset + research notes; don't invent."

## 6) Draft locally, polish with your cheapest "editor" first
Your most cost-efficient loop:
Local writer model → full draft from outline + notes
Kimi K2.5 → structural + clarity edit (remove repetition, tighten sections)
Optional for "money pages" (#1, #3, #7, #10): Sonnet → final tone/persuasion pass
This keeps cost low while reserving premium polish for pages that matter most.

## 7) On-page SEO checklist (automate)
For every article, automatically produce:
Title tag variants (60–65 chars)
Meta description (150–160 chars)
Slug
FAQ schema Q/A set (5–8)
Internal links to the cluster
**"Best for" comparison table** (very important for conversion - see WRITING_GUIDELINES.md Section 6)
Affiliate disclosure snippet

## 8) Publish + interlink + refresh loop
When you publish a spoke page:
Add it to the Pillar (or update the Pillar if already live)
Add "Related guides" links at the bottom of each page
Set a lightweight refresh cadence:
quarterly for "best in YEAR" pages
yearly for the pillar, or when prices/products change

## 9) Measure the right signals (first 2–4 weeks)
Track per article:
Impressions and average position (GSC)
CTR (title/meta quality)
Scroll depth / time on page (are readers engaged?)
Affiliate link CTR (conversion intent)
Which internal links get clicked (cluster health)
Then feed the data back into your SEO Money Score engine.
