
import csv
import os
import sqlite3
from pathlib import Path

DB_PATH = os.getenv("ESG_DB", "data/esg.db")
SCHEMA = Path(__file__).with_name("schema.sql")


def get_conn():
    conn = sqlite3.connect(
        DB_PATH,
        check_same_thread=False,
        timeout=30
    )
    conn.row_factory = sqlite3.Row
    return conn


def execute(sql, params=()):
    conn = get_conn()
    try:
        cur = conn.execute(sql, params)
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def query(sql, params=()):
    conn = get_conn()
    try:
        return conn.execute(sql, params).fetchall()
    finally:
        conn.close()


def _ensure_column(conn, table, column, definition):
    columns = {
        row["name"]
        for row in conn.execute(
            "PRAGMA table_info(%s)" % table
        ).fetchall()
    }

    if column not in columns:
        conn.execute(
            "ALTER TABLE %s ADD COLUMN %s %s"
            % (table, column, definition)
        )


def init_db():
    """Create tables, migrate company fields, and load reference data."""

    os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)

    conn = get_conn()
    loaded = 0

    try:
        conn.executescript(
            SCHEMA.read_text(encoding="utf-8")
        )

        # Add company isolation to existing conflicts table.
        _ensure_column(
            conn,
            "conflicts",
            "company",
            "TEXT"
        )

        # Add company isolation to existing questions table.
        _ensure_column(
            conn,
            "questions",
            "company",
            "TEXT"
        )

        ef_path = "data/emission_factors/emission_factors.csv"

        if os.path.exists(ef_path):
            with open(
                ef_path,
                newline="",
                encoding="utf-8"
            ) as f:
                for r in csv.DictReader(f):

                    value = (
                        float(r["value"])
                        if r["value"].strip()
                        else None
                    )

                    conn.execute(
                        "INSERT OR REPLACE INTO emission_factors "
                        "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                        (
                            r["factor_id"],
                            r["name"],
                            value,
                            r["unit"],
                            r["gas_basis"],
                            r["publisher"],
                            r["source_url"],
                            r["year"],
                            r["version"],
                            r["retrieved_on"],
                            r["notes"],
                        ),
                    )

                    loaded += 1

        uc_path = "data/emission_factors/unit_conversions.csv"

        if os.path.exists(uc_path):
            with open(
                uc_path,
                newline="",
                encoding="utf-8"
            ) as f:
                for r in csv.DictReader(f):
                    conn.execute(
                        "INSERT OR REPLACE INTO unit_conversions "
                        "VALUES (?,?,?,?)",
                        (
                            r["from_unit"],
                            r["to_unit"],
                            float(r["multiply_by"]),
                            r["basis"],
                        ),
                    )

        conn.commit()

    finally:
        conn.close()

    return loaded
