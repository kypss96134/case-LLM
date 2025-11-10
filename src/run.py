from pathlib import Path
import sys

# Allow running both as a package (python -m src.run) and directly (python src/run.py)
repo_root = Path(__file__).resolve().parent.parent

if __package__ is None:
    # running directly: ensure repo root on sys.path and import package modules via src.*
    sys.path.insert(0, str(repo_root))
    from src import data_processing, visualization, reporting
else:
    # running as a module/package
    from . import data_processing, visualization, reporting

def main():
    # load config
    config = data_processing.load_config()
    out_dir = repo_root / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)

    # process data
    df, meta = data_processing.process_data(config)

    # generate plots (saved into OUT_DIR)
    plots = visualization.generate_plots(df, config, out_dir)

    # build and open report
    report_path = reporting.build_html(
        df,
        {"text_col": config["database"]["text_column"]},
        plots,
        out_dir,
        visualization.embed_image
    )
    print(f"Report saved to: {report_path}")
    reporting.open_report(report_path)

if __name__ == "__main__":
    main()