import json
import logging
import re
from typing import Callable
from urllib.parse import urlparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import config
import handlers

import db

ROUTES = {
    ("GET", "/api/health"): handlers.health,
    ("POST", "/api/upload"): handlers.upload,
    ("GET", "/api/images"): handlers.list_images,
    ("GET", r"/api/images/popular"): handlers.list_popular,
    ("GET", "/api/images/view"): handlers.record_image_view,
    ("GET", r"/api/images/(\d+)"): handlers.get_image,
    ("DELETE", r"/api/images/(\d+)"): handlers.delete_image,
}


def find_route(method: str, path: str) -> tuple[Callable | None, list[str | None]]:
    for (route_method, pattern), handler in ROUTES.items():
        if route_method != method:
            continue

        match = re.fullmatch(pattern, path)

        if match:
            return handler, list(match.groups())

    return None, []


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.dispatch("GET")

    def do_POST(self):
        self.dispatch("POST")

    def do_DELETE(self):
        self.dispatch("DELETE")

    def dispatch(self, method: str):
        path = urlparse(self.path).path
        func, args = find_route(method, path)
        if func:
            try:
                func(self, *args)
            except Exception:
                logging.exception("Error in %s %s", method, path)
                self.send_json({"error": "Internal Server Error"}, 500)
        else:
            self.send_json({"error": f"Route {method} {path} not found"}, 404)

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
    logging.info(
        "Server started on %s:%d", config.HOST, config.PORT
    )

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
