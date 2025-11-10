# Free CSAT Analysis

Purpose: turn raw French verbatims from the SQLite DB into actionable CX insights (sentiment, keywords, visualizations and an HTML report).

Run the analysis
- From project root (where config.yaml sits):
  - python -m src.run
  - Or: python src/run.py

Quick overview of main files (src/):
- src/data_processing.py
  - Loads config (config.yaml) and reads the DB table.
  - Cleans text, computes a French‑optimized sentiment score and extracts key phrases.
  - Returns a DataFrame used by the rest of the pipeline.
- src/visualization.py
  - Creates and saves charts and a word cloud to the outputs/ folder.
  - Provides a helper to embed images as base64 for HTML.
- src/reporting.py
  - Builds the HTML report (outputs/FREE_CSAT_REPORT.html) using the visuals and data.
  - Exports enriched_verbatims.csv alongside the report.
- src/report_reader.py
  - Small helper to open or preview the generated HTML report (can use REPORT_PATH env var).
- src/run.py
  - Orchestrator: loads config, runs processing, generates visuals and writes the HTML report.
  - Designed to run as a package (`python -m src.run`) or directly (`python src/run.py`).

Config
- Edit `config.yaml` (repo root) to point to your database and correct column names. Default path is `data/db.sqlite`.

Dependencies
- Activate your venv and install requirements:
  - pip install -r requirements.txt
  - Or manually: pip install pandas textblob seaborn wordcloud pyyaml matplotlib

Outputs
- All outputs (images, HTML report, enriched CSV) are saved to:
  - /outputs/FREE_CSAT_REPORT.html
  - /outputs/enriched_verbatims.csv
  - /outputs/*.png

View the report
- macOS Terminal:
  open "outputs/FREE_CSAT_REPORT.html"
- Python helper:
  python -c "import webbrowser; webbrowser.open('file://' + '$(pwd)/outputs/FREE_CSAT_REPORT.html')"
- VS Code: open `outputs/FREE_CSAT_REPORT.html` in the Explorer and use Live Server or open in default browser.

Notes
- Run from the project root for correct config resolution.
- If switching machines, ensure `config.yaml` paths and the virtual environment are set up.