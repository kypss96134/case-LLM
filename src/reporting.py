# ...existing code...
from pathlib import Path
import webbrowser
import pandas as pd
from datetime import datetime
import os
from html import escape   # ...changed code...

def build_html(df, meta, plots: dict, out_dir: Path, embed_image_fn):
    out_dir.mkdir(parents=True, exist_ok=True)
    avg_sent = df['sentiment'].mean() if 'sentiment' in df.columns else 0.0

    neg_row = df.loc[df['sentiment'].idxmin()] if 'sentiment' in df.columns and df['sentiment'].notnull().any() else None
    pos_row = df.loc[df['sentiment'].idxmax()] if 'sentiment' in df.columns and df['sentiment'].notnull().any() else None
    neg_comment = escape(str(neg_row[meta['text_col']])) if neg_row is not None else ""
    pos_comment = escape(str(pos_row[meta['text_col']])) if pos_row is not None else ""
    neg_score = neg_row['sentiment'] if neg_row is not None else 0.0
    pos_score = pos_row['sentiment'] if pos_row is not None else 0.0

    # build embedded image HTML (base64)
    imgs = []
    for key in ['dist','words','wordcloud','canal','offer','region','advisors','negative','trend']:
        p = plots.get(key)
        if p:
            try:
                b64 = embed_image_fn(str(p))
                imgs.append(f"<img src='data:image/png;base64,{b64}' alt='{escape(key)}'/>")
            except Exception:
                # skip if embedding fails
                pass

    visuals_html = "\n".join(imgs)

    html = f"""<!DOCTYPE html>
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
        blockquote {{ background: #fff3e0; padding: 15px; border-left: 5px solid #ff9800; }}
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
        <strong>{len(df):,}</strong> customer verbatims analyzed<br>
        <strong>Average Sentiment:</strong> {avg_sent:.3f} → <span style="color:{'red' if avg_sent<0 else 'green'}">
        {'Negative overall' if avg_sent<0 else 'Positive overall'}</span><br>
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
    {visuals_html}
</div>

<div class="footer">
    <p>Analysis by Python • Pandas • TextBlob (French) • Seaborn</p>
</div>
</body>
</html>"""

    report_path = out_dir / "FREE_CSAT_REPORT.html"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(html)

    # save enriched CSV
    df.to_csv(out_dir / "enriched_verbatims.csv", index=False, encoding="utf-8-sig")
    return report_path

def open_report(path: Path):
    webbrowser.open(path.resolve().as_uri())