import uuid
import hashlib
from io import BytesIO
from pathlib import Path

from PIL import Image

import config


def extract_extension(filename: str) -> str:
    return Path(filename).suffix.lower().lstrip(".")


def validate(filename: str, data: bytes) -> str | None:
    if extract_extension(filename) not in config.ALLOWED_EXTENSIONS:
        return f"Unsupported file format ({filename}). Supported: {', '.join((f".{ext}" for ext in config.ALLOWED_EXTENSIONS))}"

    if len(data) > config.MAX_FILE_SIZE:
        return f"File {filename} is to large ({len(data) / 1024 / 1024:.1f} Mb), minimim - {config.MAX_FILE_SIZE / 1024 / 1024:.2f} Mb"

    try:
        Image.open(BytesIO(data)).verify()
    except Exception:
        return f"File {filename} is not correct image"

    return None


def calculate_image_hash(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def unique_name(original_name: str) -> str:
    return f"{uuid.uuid4().hex}.{extract_extension(original_name)}"
