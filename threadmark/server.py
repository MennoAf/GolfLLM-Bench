"""Small stdlib HTTP entry point for Threadmark."""
from __future__ import annotations
import argparse, json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse
from .repository import Repository

class Handler(BaseHTTPRequestHandler):
    repository: Repository
    server_version = "Threadmark/1"
    def _send(self, status, payload):
        body = json.dumps(payload, sort_keys=True).encode(); self.send_response(status); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def _body(self): return json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
    def do_GET(self):
        parsed = urlparse(self.path); parts = parsed.path.strip("/").split("/"); query = parse_qs(parsed.query)
        try:
            if parsed.path == "/health": return self._send(200, {"status": "ok", "service": "threadmark", "version": "threadmark-1"})
            if len(parts) == 2 and parts[0] == "memories" and parts[1] == "relationships": return self._send(400, {"error": "memory id required"})
            if len(parts) == 3 and parts[0] == "memories" and parts[2] == "relationships":
                memory = self.repository.relationships(parts[1]); return self._send(200, {"items": [r.to_dict() for r in memory]})
            if len(parts) == 2 and parts[0] == "memories":
                memory = self.repository.get(parts[1]); return self._send(200, memory.to_dict()) if memory else self._send(404, {"error": "not found"})
            if parsed.path == "/memories":
                def one(name, default=None): return query.get(name, [default])[0]
                topics = query.get("topic", []); items, total = self.repository.search(query=one("query"), topics=topics, memory_type=one("memory_type"), user_id=one("user_id"), project_id=one("project_id"), status=one("status"), limit=int(one("limit", 50)), offset=int(one("offset", 0)))
                return self._send(200, {"items": [m.to_dict() for m in items], "total": total, "limit": int(one("limit", 50)), "offset": int(one("offset", 0))})
            return self._send(404, {"error": "not found"})
        except (ValueError, KeyError, json.JSONDecodeError) as exc: self._send(400, {"error": str(exc)})
        except LookupError as exc: self._send(404, {"error": str(exc)})
    def do_POST(self):
        parts = self.path.strip("/").split("/")
        try:
            if parts[:1] == ["memories"] and len(parts) == 1:
                return self._send(201, self.repository.create(**self._body()).to_dict())
            if len(parts) == 3 and parts[0] == "memories" and parts[2] == "archive":
                memory = self.repository.archive(parts[1]); return self._send(200, memory.to_dict()) if memory else self._send(404, {"error": "not found"})
            if len(parts) == 3 and parts[0] == "memories" and parts[2] == "relationships":
                relation = self.repository.add_relationship(parts[1], **self._body()); return self._send(201, relation.to_dict())
            return self._send(404, {"error": "not found"})
        except ValueError as exc:
            self._send(409 if "duplicate relationship" in str(exc) else 400, {"error": str(exc)})
        except (KeyError, json.JSONDecodeError) as exc: self._send(400, {"error": str(exc)})
        except LookupError as exc: self._send(404, {"error": str(exc)})
    def do_PATCH(self):
        parts = self.path.strip("/").split("/")
        if len(parts) != 2 or parts[0] != "memories": return self._send(404, {"error": "not found"})
        try:
            memory = self.repository.update(parts[1], **self._body()); return self._send(200, memory.to_dict()) if memory else self._send(404, {"error": "not found"})
        except (ValueError, KeyError, json.JSONDecodeError) as exc: self._send(400, {"error": str(exc)})
    def log_message(self, *_): pass

def main():
    parser = argparse.ArgumentParser(); parser.add_argument("--host", default="127.0.0.1"); parser.add_argument("--port", type=int, default=8000); parser.add_argument("--db", default="threadmark.sqlite")
    args = parser.parse_args(); Handler.repository = Repository(args.db); ThreadingHTTPServer((args.host, args.port), Handler).serve_forever()
if __name__ == "__main__": main()
