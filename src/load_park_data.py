"""Load the Pontia World JSON files into DuckDB and build the clean `visits` table.

Usage: python src/load_park_data.py --data data/raw
The folder must hold the six JSON files and, optionally, the train/ and test/
image folders, which are used to fill in emotions missing from emocion.json.
"""
import argparse
import json
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATABASE = ROOT / "data" / "park.duckdb"

# table: (file, {column in the file: column in the database})
VISITOR_FILES = {
    "raw_rides": ("id_visitante-atracciones.json", {
        "t_id": "photo_id", "atraccion": "attraction",
        "comienzo_atraccion": "ride_hour", "tiempo_de_espera": "wait_minutes"}),
    "raw_stays": ("id_visitante-duracion.json", {
        "t_id": "photo_id", "duracion": "stay_minutes"}),
    "raw_origin": ("id_visitante-procedencia.json", {
        "t_id": "photo_id", "procedencia": "origin"}),
    "raw_tickets": ("id_visitante-ticket.json", {
        "t_id": "photo_id", "tipo_entrada": "ticket_type",
        "coste": "ticket_price", "antelacion_de_compra": "days_in_advance"}),
}


def find(folder, name):
    matches = sorted(folder.rglob(name))
    if not matches:
        raise SystemExit(f"{name} not found in {folder}")
    return matches[0]


def read_json(folder, name):
    return json.loads(find(folder, name).read_text(encoding="utf-8"))


def read_visitor_file(folder, name, columns):
    rows = [
        {"visitor_id": visitor, **{new: row[old] for old, new in columns.items()}}
        for visitor, visits in read_json(folder, name).items()
        for row in visits
    ]
    return pd.DataFrame(rows)


def read_emotions(folder):
    emotions = pd.DataFrame(read_json(folder, "emocion.json").values())
    emotions = emotions.rename(columns={
        "t_id": "photo_id", "emocion": "emotion", "tiempo_recogida": "photo_hour"})
    # The image folder name is the label, so it can replace a missing one.
    labels = {path.name: path.parent.name for path in folder.rglob("*.jpg")}
    emotions["emotion"] = emotions["emotion"].fillna(emotions["photo_id"].map(labels))
    return emotions[["photo_id", "emotion", "photo_hour"]]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data", type=Path, default=ROOT / "data" / "raw")
    parser.add_argument("--database", type=Path, default=DATABASE)
    args = parser.parse_args()

    tables = {
        table: read_visitor_file(args.data, name, columns)
        for table, (name, columns) in VISITOR_FILES.items()
    }
    ratings = read_json(args.data, "valoraciones.json")
    tables["raw_ratings"] = pd.DataFrame(ratings.items(), columns=["photo_id", "rating"])
    tables["raw_emotions"] = read_emotions(args.data)

    args.database.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(args.database)) as db:
        for table, frame in tables.items():
            db.register("frame", frame)
            db.execute(f"CREATE OR REPLACE TABLE {table} AS SELECT * FROM frame")
            db.unregister("frame")
        db.execute((ROOT / "sql" / "clean_park_data.sql").read_text(encoding="utf-8"))
        raw = db.execute("SELECT COUNT(*) FROM raw_rides").fetchone()[0]
        clean = db.execute("SELECT COUNT(*) FROM visits").fetchone()[0]
    print(f"visits: {clean:,} clean rows from {raw:,} raw rows")


if __name__ == "__main__":
    main()
