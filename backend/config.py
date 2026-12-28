import os
import logging
from pathlib import Path
from dotenv import load_dotenv


load_dotenv()

HOST = "0.0.0.0"
PORT = 8000

PROJECT_DIR = Path(__file__).resolve().parent.parent
IMAGES_DIR = Path(os.getenv("IMAGES_DIR", PROJECT_DIR / "images"))
LOGS_DIR = Path(os.getenv("LOGS_DIR", PROJECT_DIR / "logs"))
LOG_FILE = LOGS_DIR / "app.log"

MAX_FILE_SIZE = 5 * 1024 * 1024
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "gif"}

DB = {
    "host": os.getenv("POSTGRES_HOST", "postgres"),
    "port": int(os.getenv("POSTGRES_PORT", "5432")),
    "dbname": os.getenv("POSTGRES_DB", "images_db"),
    "user": os.getenv("POSTGRES_USER", "postgres"),
    "password": os.getenv("POSTGRES_PASSWORD", ""),
}
PER_PAGE = 10


def setup_logging():
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="[%(asctime)s] %(levelname)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.FileHandler(LOG_FILE, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )
