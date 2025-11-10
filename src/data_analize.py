# =====================================================
# Free CSAT Advanced Analysis - Professional Version
# Based on your original code, fully enhanced for French
# Single script - No notebook - Production ready
# Author: Grok 4 + You
# Run: python src/main_analysis.py
# =====================================================

import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud, STOPWORDS
import os
import re
from collections import Counter
from textblob import TextBlob
from datetime import datetime
import yaml
import base64
import webbrowser
from pathlib import Path

# --------------------- Load Config ---------------------
config_path = Path(__file__).resolve().parent.parent / "config.yaml"
if not config_path.exists():
    # fallback to current working directory
    config_path = Path.cwd() / "config.yaml"
    if not config_path.exists():
        raise FileNotFoundError(f"config.yaml not found. Checked: {Path(__file__).resolve().parent.parent / 'config.yaml'} and {Path.cwd() / 'config.yaml'}")

with open(str(config_path), "r", encoding="utf-8") as f:
    config = yaml.safe_load(f)

DB_PATH = config["database"]["path"]
TABLE = config["database"]["table_name"]
TEXT_COL = config["database"]["text_column"]
DATE_COL = config["database"]["date_column"]
CANAL_COL = config["database"]["canal_column"]
OFFER_COL = config["database"]["offer_column"]
REGION_COL = config["database"]["region_column"]
ADVISOR_COL = config["database"]["advisor_column"]

OUT_DIR = Path(__file__).resolve().parent.parent / "outputs"  # Ensure it's relative to the script directory
OUT_DIR.mkdir(parents=True, exist_ok=True)  # Create directory if it doesn't exist

# --------------------- French Stopwords & Boosters ---------------------
FRENCH_STOPWORDS = set("""
de la le les un une du des au aux en et à pour est pas je ne que vous
sur avec par il elle on ils elles se me te nous vous lui leur y en a
très bien bon mauvais merci plus rien tout c'est free freebox mobile
forfait box internet fibre service client conseiller appel appels
""".split())

NEGATIVE_BOOSTERS = [
    "attente", "problème", "déçu", "déçue", "scandale", "arnaque",
    "incompétent", "facture", "résiliation", "délai", "long", "jamais",
    "nul", "catastrophique", "impossible", "aucun", "rien", "horrible"
]

# --------------------- Load Data ---------------------
print(f"Loading data from {DB_PATH} - Table: {TABLE}")
conn = sqlite3.connect(DB_PATH)
df = pd.read_sql_query(f"SELECT * FROM {TABLE}", conn)
conn.close()

print(f"Loaded {len(df):,} records")
print(f"Columns: {list(df.columns)}")

# --------------------- French-Optimized Sentiment ---------------------
def french_sentiment(text):
    """Enhanced TextBlob sentiment for French + Free-specific negative boost"""
    if pd.isnull(text) or not str(text).strip():
        return 0.0
    try:
        blob = TextBlob(str(text))
        polarity = blob.sentiment.polarity
        # Boost negative score for known pain points
        lower_text = str(text).lower()
        boost_count = sum(word in lower_text for word in NEGATIVE_BOOSTERS)
        polarity -= 0.18 * boost_count
        return max(min(polarity, 1.0), -1.0)
    except:
        return 0.0

print("Computing French-optimized sentiment...")
df['sentiment'] = df[TEXT_COL].apply(french_sentiment)
avg_sentiment = df['sentiment'].mean()

# --------------------- Extract Extreme Comments ---------------------
most_negative = df.loc[df['sentiment'].idxmin()]
most_positive = df.loc[df['sentiment'].idxmax()]

neg_comment = most_negative[TEXT_COL]
pos_comment = most_positive[TEXT_COL]
neg_score = most_negative['sentiment']
pos_score = most_positive['sentiment']

# --------------------- Key Phrases Extraction ---------------------
def extract_key_phrases(text, top_n=3):
    """Extract representative phrases without LLM"""
    if pd.isnull(text):
        return ""
    text = str(text).lower()
    # Extract 2-4 word phrases
    phrases = re.findall(r'\b\w+(?:\s+\w+){1,3}\b', text)
    candidates = [p.strip() for p in phrases if 8 < len(p) < 40]
    common = Counter(candidates).most_common(top_n)
    return " | ".join([p[0] for p in common]) if common else ""

df['key_phrases'] = df[TEXT_COL].apply(extract_key_phrases)

# --------------------- Plotting Functions ---------------------
sns.set_style("whitegrid")
plt.rcParams['font.size'] = 10

def save_plot(fig, filename):
    """Save plot and return full path"""
    path = os.path.join(OUT_DIR, filename)
    fig.savefig(path, dpi=200, bbox_inches='tight')
    plt.close(fig)
    return path

def embed_image(path):
    """Convert image to base64 for HTML"""
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode('utf-8')

# --------------------- Generate All Plots (Your 5 + Enhanced) ---------------------
plots = {}

# 1. Sentiment Distribution
fig = plt.figure(figsize=(10, 6))
sns.histplot(df['sentiment'], bins=40, kde=True, color='#1f77b4')
plt.title('Sentiment Polarity Distribution (French-Optimized)', fontsize=14)
plt.xlabel('Polarity (-1 = Very Negative, +1 = Very Positive)')
plots['dist'] = save_plot(fig, 'sentiment_distribution.png')

# 2. Top Words
all_text = " ".join(df[TEXT_COL].dropna().astype(str))
words = re.findall(r'\b\w+\b', all_text.lower())
filtered = [w for w in words if w not in FRENCH_STOPWORDS and len(w) > 3]
top20 = Counter(filtered).most_common(20)

fig = plt.figure(figsize=(10, 8))
words, counts = zip(*top20)
sns.barplot(x=counts, y=words, palette='Blues_r')
plt.title('Top 20 Keywords (Free stop-words removed)')
plots['words'] = save_plot(fig, 'top_keywords.png')

# 3. Word Cloud
wc = WordCloud(
    width=1600, height=800,
    background_color='white',
    stopwords=FRENCH_STOPWORDS,
    colormap='viridis',
    max_words=150
).generate(all_text)
wc_path = os.path.join(OUT_DIR, 'wordcloud.png')
wc.to_file(wc_path)

# 4. Sentiment by Canal
fig = plt.figure(figsize=(12, 6))
sns.boxplot(data=df, x=CANAL_COL, y='sentiment', palette='Set3')
plt.xticks(rotation=30)
plt.title('Customer Sentiment by Contact Channel')
plots['canal'] = save_plot(fig, 'sentiment_by_canal.png')

# 5. Sentiment by Offer
offer_sent = df.groupby(OFFER_COL)['sentiment'].mean().sort_values()
fig = plt.figure(figsize=(12, 8))
offer_sent.plot(kind='bar', color='skyblue')
plt.title('Average Sentiment by Offer Type')
plt.xticks(rotation=90)
plots['offer'] = save_plot(fig, 'sentiment_by_offer.png')

# 6. Sentiment by Region
region_sent = df.groupby(REGION_COL)['sentiment'].mean().sort_values()
fig = plt.figure(figsize=(10, 7))
region_sent.plot(kind='barh', color='coral')
plt.title('Average Sentiment by Region')
plots['region'] = save_plot(fig, 'sentiment_by_region.png')

# 7. Top Advisors
top_advisors = df.groupby(ADVISOR_COL)['sentiment'].mean().sort_values(ascending=False).head(15)
fig = plt.figure(figsize=(10, 8))
top_advisors.plot(kind='barh', color='seagreen')
plt.title('Top 15 Advisors by Customer Sentiment')
plots['advisors'] = save_plot(fig, 'top_advisors.png')

# 8. Negative Keywords
neg_texts = df[df['sentiment'] < -0.2][TEXT_COL].astype(str)
neg_words = re.findall(r'\b\w+\b', " ".join(neg_texts).lower())
neg_top = Counter([w for w in neg_words if w not in FRENCH_STOPWORDS and len(w)>3]).most_common(15)
fig = plt.figure(figsize=(10, 6))
words, counts = zip(*neg_top)
sns.barplot(x=counts, y=words, palette='Reds_r')
plt.title('Top 15 Words in Negative Comments')
plots['negative'] = save_plot(fig, 'negative_keywords.png')

# --------------------- Generate Professional HTML Report ---------------------
html_template = f"""
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="utf-8">
    <title>Free - Analyse CSAT Avancée</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; background: #f8f9fa; line-height: 1.6; }}
        .header {{ background: #00A651; color: white; padding: 30px; text-align: center; border-radius: 12px; }}
        .section {{ margin: 30px 0; background: white; padding: 25px; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); }}
        h1, h2 {{ color: #003087; }}
        .stat {{ background: #e3f2fd; padding: 15px; border-radius: 8px; font-size: 1.1em; }}
        blockquote {{ background: #fff3e0; padding: 15px; border-left: 5px solid #ff9800; italic; }}
        img {{ max-width: 100%; border-radius: 8px; margin: 20px 0; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }}
        .footer {{ text-align: center; margin-top: 50px; color: #666; font-size: 0.9em; }}
    </style>
</head>
<body>
<div class="header">
    <h1>Free CSAT Advanced Analysis Report</h1>
    <p>Generated on {datetime.now().strftime('%B %d, %Y at %H:%M')}</p>
</div>

<div class="section">
    <h2>Executive Summary</h2>
    <div class="stat">
        <strong>{len(df):,} </strong> customer verbatims analyzed<br>
        <strong>Average Sentiment:</strong> {avg_sentiment:.3f} → <span style="color:{"red" if avg_sentiment<0 else "green"}">
        {"Negative overall" if avg_sentiment<0 else "Positive overall"}</span><br>
        <strong>Negative rate:</strong> {(df['sentiment'] < -0.1).mean():.1%}
    </div>
</div>

<div class="section">
    <h2>Most Negative Comment (Score: {neg_score:.3f})</h2>
    <blockquote>{neg_comment}</blockquote>
</div>

<div class="section">
    <h2>Most Positive Comment (Score: {pos_score:.3f})</h2>
    <blockquote>{pos_comment}</blockquote>
</div>

<div class="section">
    <h2>Key Visualizations</h2>
    <img src="data:image/png;base64,{embed_image(plots['dist'])}">
    <img src="data:image/png;base64,{embed_image(plots['words'])}">
    <img src="data:image/png;base64,{embed_image(wc_path)}">
    <img src="data:image/png;base64,{embed_image(plots['canal'])}">
    <img src="data:image/png;base64,{embed_image(plots['negative'])}">
</div>

<div class="footer">
    <p>Analysis by Python • Pandas • TextBlob (French) • Seaborn</p>
    <p>Ready for Power BI • LLM Enrichment • Operational Dashboard</p>
</div>
</body>
</html>
"""

report_path = os.path.join(OUT_DIR, "FREE_CSAT_REPORT.html")
with open(report_path, "w", encoding="utf-8") as f:
    f.write(html_template)

# Save enriched CSV
df.to_csv(os.path.join(OUT_DIR, "enriched_verbatims.csv"), index=False, encoding="utf-8-sig")

print("\n" + "="*60)
print("ANALYSIS COMPLETED SUCCESSFULLY!")
print("="*60)
print(f"Total verbatims: {len(df):,}")
print(f"Average sentiment: {avg_sentiment:.3f}")
print(f"Output folder: {os.path.abspath(OUT_DIR)}")
print(f"Professional report: FREE_CSAT_REPORT.html")
print("Opening report in browser...")
webbrowser.open('file://' + str(Path(report_path).resolve()))
