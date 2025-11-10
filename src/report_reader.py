# ...existing code...
# show in default browser
import webbrowser, pathlib, os
from pathlib import Path

# prefer explicit environment variable (optional) -> REPORT_PATH
env_path = os.getenv("REPORT_PATH")                            # ...changed code...

if env_path:
    report_path = Path(env_path)
else:
    # resolve relative to project root (two levels up from this script)
    repo_root = Path(__file__).resolve().parent.parent         # ...changed code...
    report_path = repo_root / "outputs" / "FREE_CSAT_REPORT.html"

# fallback to current working directory if not found
if not report_path.exists():
    alt = Path.cwd() / "outputs" / "FREE_CSAT_REPORT.html"
    if alt.exists():
        report_path = alt
    else:
        raise FileNotFoundError(f"Report not found. Checked: {report_path} and {alt}. "
                                "Set REPORT_PATH env var to override.")

webbrowser.open(report_path.resolve().as_uri())

# or read HTML content
p = str(report_path)                                           # ...changed code...
with open(p, "r", encoding="utf-8") as f:
    html = f.read()
print(html[:1000])  # preview
# ...existing code...