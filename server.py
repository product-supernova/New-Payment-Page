"""Static server for the prototypes + POST /api/tts (Cartesia sonic-2), per nova-tts-rive-port.md.

Run:  python3 server.py [port]
Key:  CARTESIA_API_KEY from the environment, else from .env.local next to this file.
"""
import json
import os
import sys
import urllib.error
import urllib.request
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
CARTESIA_VOICE_ID = "95d51f79-c397-46f9-b49a-23763d3eaa2d"
CARTESIA_API_VERSION = "2024-06-10"


def load_key():
    key = os.environ.get("CARTESIA_API_KEY")
    if key:
        return key.strip()
    try:
        with open(os.path.join(ROOT, ".env.local")) as f:
            for line in f:
                if line.startswith("CARTESIA_API_KEY="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    except FileNotFoundError:
        pass
    return None


class Handler(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".riv": "application/octet-stream", ".wasm": "application/wasm"}

    def do_GET(self):
        # never serve the key file
        if self.path.split("?")[0].lstrip("/").startswith(".env"):
            self.send_error(404)
            return
        super().do_GET()

    def do_POST(self):
        if self.path != "/api/tts":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length") or 0)
            text = (json.loads(self.rfile.read(length) or b"{}").get("text") or "").strip()
        except (ValueError, json.JSONDecodeError):
            text = ""
        if not text:
            self.send_error(400, "Bad request")
            return
        key = load_key()
        if not key:
            self.send_error(500, "CARTESIA_API_KEY not set")
            return
        body = json.dumps({
            "model_id": "sonic-2",  # not sonic-english: sonic-2 auto-detects Hinglish etc.
            "transcript": text,
            "voice": {"mode": "id", "id": CARTESIA_VOICE_ID},
            "output_format": {"container": "mp3", "encoding": "mp3", "sample_rate": 44100},
        }).encode()
        req = urllib.request.Request(
            "https://api.cartesia.ai/tts/bytes", data=body, method="POST",
            headers={"Cartesia-Version": CARTESIA_API_VERSION, "X-API-Key": key, "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as res:
                audio = res.read()
        except (urllib.error.URLError, TimeoutError) as e:
            self.log_error("TTS failed: %s", getattr(e, "code", e))
            self.send_error(502, "TTS unavailable")
            return
        self.send_response(200)
        self.send_header("Content-Type", "audio/mpeg")
        self.send_header("Cache-Control", "public, max-age=86400, immutable")
        self.send_header("Content-Length", str(len(audio)))
        self.end_headers()
        self.wfile.write(audio)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5179
    print(f"Serving {ROOT} on http://localhost:{port}")
    ThreadingHTTPServer(("", port), partial(Handler, directory=ROOT)).serve_forever()
