import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud
import re
from collections import Counter
from pathlib import Path
import base64
import os

sns.set_style("whitegrid")
plt.rcParams['font.size'] = 10

def ensure_out_dir(out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)

def save_plot(fig, out_dir: Path, filename: str) -> str:
    ensure_out_dir(out_dir)
    path = out_dir / filename
    fig.savefig(str(path), dpi=200, bbox_inches='tight')
    plt.close(fig)
    return str(path)

def embed_image(path: str) -> str:
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode('utf-8')

def generate_plots(df, config, out_dir: Path):
    text_col = config["database"]["text_column"]
    canal_col = config["database"]["canal_column"]
    offer_col = config["database"]["offer_column"]
    region_col = config["database"]["region_column"]
    advisor_col = config["database"]["advisor_column"]
    date_col = config["database"]["date_column"]

    plots = {}

    # 1 sentiment distribution
    fig = plt.figure(figsize=(10,6))
    sns.histplot(df['sentiment'].dropna(), bins=40, kde=True, color='#1f77b4')
    plt.title('Sentiment Polarity Distribution')
    plots['dist'] = save_plot(fig, out_dir, 'sentiment_distribution.png')

    # 2 top words
    all_text = " ".join(df[text_col].dropna().astype(str))
    words = re.findall(r'\b\w+\b', all_text.lower())
    filtered = [w for w in words if w not in set() and len(w) > 3]  # no stopwords here, can be passed later
    top20 = Counter(filtered).most_common(20)
    if top20:
        fig = plt.figure(figsize=(10,8))
        words_list, counts = zip(*top20)
        sns.barplot(x=list(counts), y=list(words_list), palette='Blues_r')
        plots['words'] = save_plot(fig, out_dir, 'top_keywords.png')

    # 3 wordcloud
    if all_text.strip():
        wc = WordCloud(width=1600, height=800, background_color='white', max_words=150).generate(all_text)
        wc_path = out_dir / 'wordcloud.png'
        wc.to_file(str(wc_path))
        plots['wordcloud'] = str(wc_path)

    # 4 by canal
    if canal_col in df.columns:
        fig = plt.figure(figsize=(12,6))
        sns.boxplot(data=df, x=canal_col, y='sentiment', palette='Set3')
        plt.xticks(rotation=30)
        plots['canal'] = save_plot(fig, out_dir, 'sentiment_by_canal.png')

    return plots