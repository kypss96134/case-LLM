# Free CSAT Analysis

**Goal**: Turn raw French verbatim from `db.sqlite` into actionable CX insights for Free (telecom operator).

**How it works**: Please open the src folder and click the data_aanalyze.py, then run this python file, it will do the analysis.

**What this script does**:
1. Loads table `csat_extract` using pure SQLite + Pandas (no extra installs).
2. Computes **French-optimized sentiment** (TextBlob + Free-specific negative boosters for words like "résiliation", "attente", "facture").
3. Extracts key phrases automatically (no LLM needed).
4. Generates **10 production-grade visuals**:
   - Sentiment distribution & word cloud
   - Top keywords + negative topics
   - Cross-analysis: canal, offer, region, monthly trend, top 15 advisors
5. Exports everything + HTML report

**Tech stack**: Pandas • TextBlob (fr) • Seaborn • WordCloud • SQLite (built-in)