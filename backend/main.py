from http.server import BaseHTTPRequestHandler, HTTPServer

import config
import handlers


ROUTES = {
    ("GET", "api/health"): handlers.health,
    ("POST", "api/upload"): handlers.upload,
    
}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.dispatch("GET")
        
    def do_POST(self):
        self.dispatch("POST")
            
    def dispatch(self, method: str):
        key = (method.upper(), self.path)
        
        if func := ROUTES.get(key):
            func(self)
            
            
    def send_html(self, html: str, status: int = 200):
        body = html.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-type", "text/html; charset-utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        
        
def main():
    server = HTTPServer((config.HOST, config.PORT), Handler)
    print("Server start !")
    server.serve_forever()
    
if __name__ == "__main__":
    main()
