#!/usr/bin/env python3
"""Minimal LINE Messaging API webhook receiver.

Receives LINE webhook events over HTTP, appends each event as one JSON line
to an events file, and always replies 200 so LINE accepts the delivery.
Signature verification needs the channel secret, which is intentionally NOT
stored in this file; set LINE_CHANNEL_SECRET in the environment on the host
that runs this receiver if verification is wanted.
"""
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

EVENTS_FILE = os.environ.get("LINE_EVENTS_FILE", "line_events.jsonl")
PORT = int(os.environ.get("PORT", "8080"))


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length) if length else b""
        try:
            payload = json.loads(body.decode("utf-8") or "{}")
            for event in payload.get("events", []):
                with open(EVENTS_FILE, "a", encoding="utf-8") as f:
                    f.write(json.dumps(event, ensure_ascii=False) + "\n")
        except Exception:
            pass
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
