import sqlite3
import pandas as pd
import re
from textblob import TextBlob
from collections import Counter
from pathlib import Path
import yaml

# French stopwords / boosters (kept here for reuse)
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

def locate_config():
    repo_root = Path(__file__).resolve().parent.parent
    config_path = repo_root / "config.yaml"
    if not config_path.exists():
        alt = Path.cwd() / "config.yaml"
        if not alt.exists():
            raise FileNotFoundError(f"config.yaml not found. Checked: {config_path} and {alt}")
        config_path = alt
    return config_path

def load_config(path: Path = None):
    if path is None:
        path = locate_config()
    with open(str(path), "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def load_data(db_path: str, table: str) -> pd.DataFrame:
    conn = sqlite3.connect(db_path)
    df = pd.read_sql_query(f"SELECT * FROM {table}", conn)
    conn.close()
    return df

def french_sentiment(text: str) -> float:
    if pd.isnull(text) or not str(text).strip():
        return 0.0
    try:
        blob = TextBlob(str(text))
        polarity = blob.sentiment.polarity
        lower_text = str(text).lower()
        boost_count = sum(word in lower_text for word in NEGATIVE_BOOSTERS)
        polarity -= 0.18 * boost_count
        return max(min(polarity, 1.0), -1.0)
    except Exception:
        return 0.0

def extract_key_phrases(text: str, top_n: int = 3) -> str:
    if pd.isnull(text):
        return ""
    text = str(text).lower()
    phrases = re.findall(r'\b\w+(?:\s+\w+){1,3}\b', text)
    candidates = [p.strip() for p in phrases if 8 < len(p) < 40]
    common = Counter(candidates).most_common(top_n)
    return " | ".join([p[0] for p in common]) if common else ""

def process_data(config: dict) -> tuple[pd.DataFrame, dict]:   # ...changed code...
    db_path = config["database"]["path"]
    table = config["database"]["table_name"]
    text_col = config["database"]["text_column"]
    date_col = config["database"]["date_column"]

    df = load_data(db_path, table)
    df[text_col] = df[text_col].astype(str)
    df['sentiment'] = df[text_col].apply(french_sentiment)
    df['key_phrases'] = df[text_col].apply(extract_key_phrases)
    # safe parse dates if present
    if date_col in df.columns:
        df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
    meta = {
        "db_path": db_path,
        "table": table,
        "text_col": text_col,
        "date_col": date_col
    }
    return df, meta