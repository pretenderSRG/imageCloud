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
            logging.warning("DB is not ready (%d/%d): %s", attempt, attempts, e)
            time.sleep(delay)
    raise RuntimeError("Failed to connect to the database")


def find_image_by_hash(image_hash: str) -> bool:
    with connect() as conn:
        return conn.execute(
            "SELECT 1 FROM images WHERE image_hash = %s LIMIT 1",
            (image_hash,),
        ).fetchone() is not None


def insert_image(
    filename: str,
    original_name: str,
    size: int,
    file_type: str,
    image_hash: str,
) -> int:
    with connect() as conn:
        row = conn.execute(
            "INSERT INTO images "
            "(filename, original_name, size, file_type, image_hash) "
            "VALUES (%s, %s, %s, %s, %s) RETURNING id",
            (filename, original_name, size, file_type, image_hash),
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


def increment_views(image_id: int) -> dict | None:
    with connect() as conn:
        return conn.execute(
            "UPDATE images SET views = views + 1 "
            "WHERE id = %s RETURNING *",
            (image_id,),
        ).fetchone()


def increment_views_by_filename(filename: str) -> dict | None:
    with connect() as conn:
        return conn.execute(
            "UPDATE images SET views = views + 1 "
            "WHERE id = ("
            "SELECT id FROM images WHERE filename = %s ORDER BY id DESC LIMIT 1"
            ") RETURNING id, views",
            (filename,),
        ).fetchone()


def get_popular(limit: int) -> list[dict]:
    with connect() as conn:
        return conn.execute(
            "SELECT * FROM images ORDER BY views DESC, id DESC LIMIT %s",
            (limit,),
        ).fetchall()


def delete_image(image_id: int) -> dict | None:
    with connect() as conn:
        deleted = conn.execute(
            "DELETE FROM images WHERE id = %s "
            "RETURNING filename",
            (image_id,),
        ).fetchone()
        if deleted is None:
            return None

        remaining = conn.execute(
            "SELECT count(*) AS n FROM images WHERE filename = %s",
            (deleted["filename"],),
        ).fetchone()["n"]
        return {
            "filename": deleted["filename"],
            "last_reference": remaining == 0,
        }
