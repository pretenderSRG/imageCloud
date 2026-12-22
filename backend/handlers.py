from http.server import BaseHTTPRequestHandler
import logging
import math
from threading import Lock
from urllib.parse import parse_qs, urlparse

import config
from multipart import parse_file
from validators import validate, validate_unique, unique_name, extract_extension
import db

UPLOAD_LOCK = Lock()


def health(request: BaseHTTPRequestHandler):
    request.send_json({"success": True})


def upload(request: BaseHTTPRequestHandler):
    length = int(request.headers.get("Content-Length") or 0)
    if length > config.MAX_FILE_SIZE + 64 * 1024:
        logging.error("Request too large (%d byte)", length)
        request.send_json(
            {
                "error": f"File is too large, max size: {config.MAX_FILE_SIZE / 1024 / 1024:.1f} MB"
            },
            413,
        )
        return

    body = request.rfile.read(length)

    original_name, data = parse_file(request.headers.get("Content-Type", ""), body)

    if not original_name or data is None:
        logging.error("Request without a file (file field)")
        request.send_json({"error": "No file selected"}, 400)
        return

    if error := validate(original_name, data):
        logging.error(error)
        request.send_json(
            {
                "error": error,
            },
            422,
        )
        return

    with UPLOAD_LOCK:
        duplicate_error, image_hash = validate_unique(data, db.find_image_by_hash)
        if duplicate_error:
            logging.info("%s: %s", duplicate_error, original_name)
            request.send_json({"error": duplicate_error}, 409)
            return

        filename = unique_name(original_name)
        path = config.IMAGES_DIR / filename
        path.write_bytes(data)

        try:
            image_id = db.insert_image(
                filename,
                original_name,
                len(data),
                extract_extension(filename),
                image_hash,
            )
        except Exception as e:
            path.unlink(missing_ok=True)
            logging.error("Database error for  %s: %s", filename, e)
            request.send_json({"error": "Database error"}, 500)
            return

    logging.info("Image %s uploaded (original: %s)", filename, original_name)
    request.send_json(
        {
            "id": image_id,
            "filename": filename,
            "original_name": original_name,
            "url": f"/images/{filename}",
        },
        201,
    )


def list_images(request: BaseHTTPRequestHandler):
    page = _page_from(request.path)
    rows, total = db.fetch_page(page)
    request.send_json(
        {
            "items": [_image_json(row) for row in rows],
            "page": page,
            "pages": max(1, math.ceil(total / config.PER_PAGE)),
            "total": total,
        }
    )


def delete_image(request: BaseHTTPRequestHandler, image_id: str):
    try:
        deleted = db.delete_image(str(image_id))
    except Exception as e:
        logging.error("Database error deleting image %d: %s", image_id, e)
        request.send_json({"error": "Database error"}, 500)
        return

    if deleted is None:
        request.send_json({"error": "Image not found"}, 404)
        return

    if deleted["last_reference"]:
        path = config.IMAGES_DIR / deleted["filename"]
        try:
            path.unlink(missing_ok=True)
        except OSError as e:
            logging.error("Could not delete image file %s: %s", path, e)

    logging.info("Image row %d deleted (%s)", image_id, deleted["filename"])
    request.send_json({"success": True})


def _image_json(row: dict) -> dict:
    """Database row for list.js."""
    return {
        "id": row["id"],
        "filename": row["filename"],
        "original_name": row["original_name"],
        "size_kb": round(row["size"] / 1024, 1),
        "upload_time": f"{row['upload_time']:%Y-%m-%d %H:%M:%S}",
        "file_type": row["file_type"],
        "url": f"/images/{row['filename']}",
    }


def _page_from(path: str) -> int:
    """?page=2 -> 2; None, 0, abc -> 1."""
    raw = parse_qs(urlparse(path).query).get("page", ["1"])[0]
    return max(1, int(raw)) if raw.isdigit() else 1
