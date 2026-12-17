import json
import logging
from urllib.parse import urlparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import config
import handlers

import backend.db as db

ROUTES = {
    ("GET", "/api/health"): handlers.health,
    ("POST", "/api/upload"): handlers.upload,
    ("GET", "/api/images"): handlers.list_images,
}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.dispatch("GET")

    def do_POST(self):
        self.dispatch("POST")

    def dispatch(self, method: str):
        path = urlparse(self.path).path
        if func := ROUTES.get((method, path)):
            try:
                func(self)
            except Exception:
                logging.exception(f"Помилка в {method} {path}")
                self.send_json({"error": "Внутрішня помилка сервера"}, 500)
        else:
            self.send_json({"error": f"Маршрут {method} {path} не знайдено"}, 404)

    def send_json(self, json_body: dict, status: int = 200):
        body = json.dumps(json_body, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    config.setup_logging()
    config.IMAGES_DIR.mkdir(exist_ok=True, parents=True)
    db.wait_for_db()
    server = ThreadingHTTPServer((config.HOST, config.PORT), Handler)
    logging.info(f"Сервер запущено на {config.HOST}:{config.PORT}")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
