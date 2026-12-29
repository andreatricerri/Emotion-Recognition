"""Run the SQL files and draw one chart for each.

Usage: python src/run_queries.py            run every query that has its data
       python src/run_queries.py models     run only sql/models

Each .sql file starts with a title and a chart line:
    -- title: What the result shows
    -- chart: barh | label column | value column[, value column]
"""
import sys
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATABASE = ROOT / "data" / "park.duckdb"
CHARTS = ROOT / "images" / "charts"
INK, SOFT = "#14161a", "#545a61"
COLORS = ["#0086a0", "#d9622b"]


def connect():
    """Open an in-memory database with the result CSVs and, if loaded, the park data."""
    db = duckdb.connect()
    for path in sorted((ROOT / "results").glob("*.csv")):
        db.read_csv(str(path)).create(path.stem)
    if DATABASE.exists():
        db.execute(f"ATTACH '{DATABASE}' AS park (READ_ONLY)")
        db.execute("CREATE VIEW visits AS SELECT * FROM park.visits")
    return db


def read_query(path):
    """Return the SQL text and the settings written in its header."""
    sql = Path(path).read_text(encoding="utf-8")
    header = dict(
        line[3:].split(": ", 1) for line in sql.splitlines()
        if line.startswith(("-- title: ", "-- chart: "))
    )
    kind, label, values = (part.strip() for part in header["chart"].split("|"))
    return sql, header["title"], kind, label, [v.strip() for v in values.split(",")]


def draw(frame, title, kind, label, values):
    height = 1.6 + 0.38 * len(frame) if kind == "barh" else 4.4
    figure, axis = plt.subplots(figsize=(9, height), layout="constrained")
    names = frame[label].astype(str)
    if kind == "barh":
        bars = axis.barh(names, frame[values[0]], color=COLORS[0], height=0.65)
        axis.bar_label(bars, padding=4, color=INK, fmt="{:,.10g}")
        axis.invert_yaxis()
        axis.xaxis.set_visible(False)
        axis.margins(x=0.12)
    elif kind == "line":
        axis.plot(frame[label], frame[values[0]], color=COLORS[0], linewidth=2)
        axis.set_ylim(bottom=0)
        figure.autofmt_xdate()
    else:
        width = 0.8 / len(values)
        positions = np.arange(len(frame))
        for i, value in enumerate(values):
            offset = (i - (len(values) - 1) / 2) * width
            bars = axis.bar(positions + offset, frame[value], width * 0.94, color=COLORS[i],
                            label=value.removesuffix("_pct").replace("_", " "))
            axis.bar_label(bars, padding=2, color=INK, fontsize=9, fmt="{:.3g}")
        axis.set_xticks(positions, names)
        axis.yaxis.set_visible(False)
        axis.margins(y=0.12)
        if len(values) > 1:
            figure.legend(loc="outside lower left", ncols=len(values), frameon=False)
    if any(value.endswith("_pct") for value in values):
        title += " (%)"
    axis.set_title(title, loc="left", fontsize=14, color=INK, pad=12)
    axis.spines[:].set_visible(False)
    axis.tick_params(length=0, colors=SOFT)
    return figure


def run(db, path):
    """Run one SQL file and return its result as a DataFrame and a chart."""
    sql, *chart = read_query(path)
    frame = db.sql(sql).df()
    return frame, draw(frame, *chart)


def main():
    folders = sys.argv[1:] or ["models", "park"]
    CHARTS.mkdir(parents=True, exist_ok=True)
    db = connect()
    for folder in folders:
        if folder == "park" and not DATABASE.exists():
            print("park: skipped, run src/load_park_data.py first")
            continue
        for path in sorted((ROOT / "sql" / folder).glob("*.sql")):
            frame, figure = run(db, path)
            output = CHARTS / f"{folder}_{path.stem}.png"
            figure.savefig(output, dpi=150)
            plt.close(figure)
            print(f"\n{folder}/{path.name} -> {output.relative_to(ROOT)}")
            print(frame.to_string(index=False))


if __name__ == "__main__":
    main()
