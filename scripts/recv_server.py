# -*- coding: utf-8 -*-
"""本地接收端: 页面内脚本把抓到的 JSON POST 到 http://127.0.0.1:8765/<name>"""
import http.server
import os
import time

OUT = r"D:\DeepSeek\caucm9\recv"
os.makedirs(OUT, exist_ok=True)


class H(http.server.BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Access-Control-Allow-Methods", "POST,GET,OPTIONS")

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_POST(self):
        n = int(self.headers.get("Content-Length", "0") or 0)
        body = self.rfile.read(n)
        name = self.path.strip("/").replace("/", "_") or "root"
        fn = os.path.join(OUT, name + ".json")
        part = fn + ".part"
        with open(part, "wb") as f:
            f.write(body)
        os.replace(part, fn)
        self.send_response(200)
        self._cors()
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"ok")
        print("saved %s %d bytes" % (fn, len(body)), flush=True)

    def do_GET(self):
        self.send_response(200)
        self._cors()
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"alive")

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("listening on http://127.0.0.1:8765 ->", OUT, flush=True)
    http.server.HTTPServer(("127.0.0.1", 8765), H).serve_forever()
