# ...existing code...
import sqlite3
import pandas as pd
from textblob import TextBlob
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud, STOPWORDS
import os
import re
from collections import Counter

# Connect to the SQLite database
DB_PATH = 'db.sqlite'
conn = sqlite3.connect(DB_PATH)

# Read table into a pandas DataFrame
df = pd.read_sql_query("SELECT * FROM csat_extract", conn)

# Quickly inspect columns
print("Columns in table:", df.columns)

# Show a few verbatim comments
print(df['commentaire'].head())

# Perform simple sentiment analysis using TextBlob
def get_sentiment(text):
    if pd.isnull(text):
        return None
    return TextBlob(text).sentiment.polarity

df['sentiment'] = df['commentaire'].apply(get_sentiment)

# Show summary statistics for sentiment
avg_sent = df['sentiment'].mean()
print("Average sentiment:", avg_sent)
print("Sentiment distribution:", df['sentiment'].describe())

# Extract most negative and most positive comments
most_neg = df.loc[df['sentiment'].idxmin()]['commentaire'] if df['sentiment'].notnull().any() else ""
most_pos = df.loc[df['sentiment'].idxmax()]['commentaire'] if df['sentiment'].notnull().any() else ""
print("Most negative comment:\n", most_neg)
print("Most positive comment:\n", most_pos)

# Prepare output directory
OUT_DIR = 'analysis_output'
os.makedirs(OUT_DIR, exist_ok=True)

# 1) Sentiment distribution plot
plt.figure(figsize=(8,5))
sns.histplot(df['sentiment'].dropna(), bins=30, kde=True, color='steelblue')
plt.title('Sentiment Polarity Distribution')
plt.xlabel('Polarity (-1 to 1)')
plt.ylabel('Count')
sentiment_plot = os.path.join(OUT_DIR, 'sentiment_hist.png')
plt.tight_layout()
plt.savefig(sentiment_plot, dpi=150)
plt.close()

# 2) Word frequency (top 20) from comments
comments_text = " ".join(df['commentaire'].dropna().astype(str).values)
# simple tokenization and cleanup
words = re.findall(r'\b\w+\b', comments_text.lower())
# filter stopwords and short tokens
stopwords = set(STOPWORDS)
filtered = [w for w in words if w not in stopwords and len(w) > 2]
counter = Counter(filtered)
top_words = counter.most_common(20)

# bar plot for top words
if top_words:
    labels, counts = zip(*top_words)
    plt.figure(figsize=(10,5))
    sns.barplot(x=list(counts), y=list(labels), palette='viridis')
    plt.title('Top 20 Words in Comments')
    plt.xlabel('Count')
    plt.tight_layout()
    words_plot = os.path.join(OUT_DIR, 'top_words.png')
    plt.savefig(words_plot, dpi=150)
    plt.close()
else:
    words_plot = None

# 3) Word cloud
if comments_text.strip():
    wc = WordCloud(width=1200, height=600, background_color='white',
                   stopwords=STOPWORDS).generate(comments_text)
    wc_path = os.path.join(OUT_DIR, 'wordcloud.png')
    wc.to_file(wc_path)
else:
    wc_path = None

# 4) Generate a simple HTML report embedding the visuals and key stats
report_path = os.path.join(OUT_DIR, 'analysis_report.html')
with open(report_path, 'w', encoding='utf-8') as f:
    f.write(f"<html><head><meta charset='utf-8'><title>Analysis Report</title></head><body>")
    f.write(f"<h1>Data Analysis & Text Visualization</h1>")
    f.write(f"<h2>Sentiment summary</h2>")
    f.write(f"<p>Average sentiment: {avg_sent:.4f}</p>")
    f.write("<p><strong>Most negative comment:</strong><br>" + (most_neg or "N/A") + "</p>")
    f.write("<p><strong>Most positive comment:</strong><br>" + (most_pos or "N/A") + "</p>")
    if os.path.exists(sentiment_plot):
        f.write("<h2>Sentiment Distribution</h2>")
        f.write(f"<img src='{os.path.basename(sentiment_plot)}' style='max-width:800px;'>")
    if words_plot and os.path.exists(words_plot):
        f.write("<h2>Top Words</h2>")
        f.write(f"<img src='{os.path.basename(words_plot)}' style='max-width:800px;'>")
    if wc_path and os.path.exists(wc_path):
        f.write("<h2>Word Cloud</h2>")
        f.write(f"<img src='{os.path.basename(wc_path)}' style='max-width:800px;'>")
    f.write("</body></html>")

# Copy images into same folder as HTML (they are already created there)
# Print output locations
print("Saved visuals to:", OUT_DIR)
print("Report saved to:", report_path)

conn.close()
# ...existing code...