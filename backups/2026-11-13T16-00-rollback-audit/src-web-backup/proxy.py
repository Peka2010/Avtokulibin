#!/usr/bin/env python3
"""
Development Proxy — Serves web static files + proxies API to backend

Usage:
    python proxy.py

This solves the CORS problem during development:
- Serves src/web/ on http://localhost:3000
- Proxies /api/* to backend at http://localhost:8000
- No CORS config needed on the backend for localhost:3000

The backend CORS_ORIGINS should include: http://localhost:3000
"""

import http.server
import json
import sys
import urllib.request
import urllib.parse
from pathlib import Path

# Configuration
WEB_DIR = Path(__file__).parent / "web"  # src/web/
BACKEND_URL = "http://localhost:8000"     # Backend API server
PORT = 3000                              # Dev server port


class ProxyHandler(http.server.SimpleHTTPRequestHandler):
    """Handles both static file serving and API proxying."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB_DIR), **kwargs)

    def log_message(self, format, *args):
        """Override logging to include method and status."""
        print(f"[{self.log_date_time_string()}] {args[0]}")

    def _proxy_request(self, method):
        """Proxy request to backend API."""
        # Parse the path to get query parameters
        parsed = urllib.parse.urlparse(self.path)
        backend_path = f"{BACKEND_URL}{parsed.path}"
        
        # Read request body
        body = None
        if self.headers.get("Content-Length"):
            content_length = int(self.headers["Content-Length"])
            body = self.rfile.read(content_length)

        # Forward headers (except hop-by-hop)
        headers = {}
        skip_headers = {
            "host", "content-length", "transfer-encoding",
            "connection", "keep-alive"
        }
        for key, value in self.headers.items():
            if key.lower() not in skip_headers:
                headers[key] = value

        # Create request
        req = urllib.request.Request(backend_path, data=body, method=method)
        for key, value in headers.items():
            req.add_header(key, value)

        try:
            # Forward request to backend
            response = urllib.request.urlopen(req, timeout=30)
            response_body = response.read()
            response_headers = response.headers

            # Send response back to browser
            self.send_response(response.status)
            for key, value in response_headers.items():
                if key.lower() not in ("transfer-encoding", "connection"):
                    self.send_header(key, value)
            self.end_headers()
            self.wfile.write(response_body)

        except urllib.error.HTTPError as e:
            # Forward error response
            error_body = e.read()
            self.send_response(e.code)
            for key, value in e.headers.items():
                if key.lower() not in ("transfer-encoding", "connection"):
                    self.send_header(key, value)
            self.end_headers()
            self.wfile.write(error_body)

        except Exception as e:
            self.send_error(502, f"Bad Gateway: {e}")

    def do_GET(self):
        if self.path.startswith("/api/"):
            self._proxy_request("GET")
        else:
            super().do_GET()

    def do_POST(self):
        if self.path.startswith("/api/"):
            self._proxy_request("POST")
        else:
            super().do_POST()

    def do_PUT(self):
        if self.path.startswith("/api/"):
            self._proxy_request("PUT")
        else:
            super().do_PUT()

    def do_DELETE(self):
        if self.path.startswith("/api/"):
            self._proxy_request("DELETE")
        else:
            super().do_DELETE()

    def do_OPTIONS(self):
        """Handle CORS preflight."""
        if self.path.startswith("/api/"):
            self.send_response(200)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
            self.send_header("Access-Control-Max-Age", "3600")
            self.end_headers()
        else:
            super().do_OPTIONS()

    def guess_type(self, path):
        """Override to handle .html files correctly."""
        if path.endswith(".html"):
            return "text/html; charset=utf-8"
        return super().guess_type(path)


def main():
    print(f"Starting dev proxy server...")
    print(f"  Web files:  {WEB_DIR.absolute()}")
    print(f"  Backend:    {BACKEND_URL}")
    print(f"  Server:     http://localhost:{PORT}")
    print(f"  Press Ctrl+C to stop\n")

    server = http.server.HTTPServer(("0.0.0.0", PORT), ProxyHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        server.server_close()


if __name__ == "__main__":
    # Verify web directory exists
    if not WEB_DIR.exists():
        print(f"ERROR: Web directory not found: {WEB_DIR}")
        print("Make sure this script is in the same directory as src/web/")
        sys.exit(1)

    # Verify backend is running
    try:
        urllib.request.urlopen(f"{BACKEND_URL}/api/v1/health", timeout=2)
        print(f"Backend is reachable at {BACKEND_URL}")
    except Exception:
        print(f"⚠️  WARNING: Backend not reachable at {BACKEND_URL}")
        print("   Make sure the backend is running: uvicorn src.app:app --reload")

    main()
