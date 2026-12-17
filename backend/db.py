import logging
import time

import psycopg
from psycopg.rows import dict_row

import config


def connect():
    return psycopg.connect(**config.DB, row_factory=dict_row)


def wait_for_db(attempts: int = 10, delay: float = 1.0):
    for attempt in range(1, attempts+1):
        try:
            with connect():
                return
        except Exception as e:
            logging.warning(f"DB is not readdy ({attempt}/{attempts}): {e}")
            time.sleep(delay)
    raise RuntimeError("Failed to connect to the database")


def insert_image(filename: str, original_name: str, size: int, file_type: str) -> int:
    with connect() as conn:
        row = conn.execute(
            f"INSERT INTO images (filename, original_name, size, file_type)"
            "VALUES (%s, %s, %s, %s) RETURNING id",
            (filename, original_name, size, file_type),
        ).fetchone()
        return row["id"]


def fetch_page(page: int) -> tuple[list[dict], int]:
    offset = (page - 1) * config.PER_PAGE
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM images ORDER BY upload_time DESC, id DESC LIMIT %s OFFSET %s",
            (config.PER_PAGE, offset),
        ).fetchall()
        total = conn.execute("SELECT count(*) AS n FROM images").fetchone()["n"]
    return rows, total

