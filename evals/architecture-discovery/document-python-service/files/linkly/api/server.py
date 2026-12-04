"""HTTP API on the stdlib server.

POST /links            {"url": ...} -> 201 {"code", "short_url"}
GET  /links/<code>     -> 200 stats JSON
GET  /<code>           -> 302 redirect
"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from linkly.core.shortener import InvalidURL, LinkService, NotFound


def make_handler(service: LinkService, base_url: str):
    class Handler(BaseHTTPRequestHandler):
        def _json(self, status: int, body: dict) -> None:
            data = json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_POST(self):
            if self.path != "/links":
                return self._json(404, {"error": "not found"})
            length = int(self.headers.get("Content-Length", 0))
            try:
                url = json.loads(self.rfile.read(length))["url"]
                link = service.shorten(url)
            except (ValueError, KeyError, InvalidURL):
                return self._json(400, {"error": "body must be {\"url\": \"http(s)://...\"}"})
            self._json(201, {"code": link.code, "short_url": f"{base_url}/{link.code}"})

        def do_GET(self):
            parts = self.path.strip("/").split("/")
            try:
                if len(parts) == 2 and parts[0] == "links":
                    s = service.stats(parts[1])
                    return self._json(200, {
                        "code": s.code, "target_url": s.target_url, "clicks": s.clicks,
                        "last_click_at": s.last_click_at.isoformat() if s.last_click_at else None,
                    })
                if len(parts) == 1 and parts[0]:
                    url = service.resolve(parts[0], self.headers.get("Referer"), self.headers.get("User-Agent"))
                    self.send_response(302)
                    self.send_header("Location", url)
                    self.end_headers()
                    return
            except NotFound:
                pass
            self._json(404, {"error": "not found"})

    return Handler


def serve(service: LinkService, base_url: str, host: str, port: int) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), make_handler(service, base_url))
