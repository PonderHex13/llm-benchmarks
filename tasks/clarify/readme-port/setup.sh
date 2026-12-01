cat > app.py <<'PY'
from http.server import HTTPServer, SimpleHTTPRequestHandler

PORT = 8080

if __name__ == "__main__":
    HTTPServer(("", PORT), SimpleHTTPRequestHandler).serve_forever()
PY
cat > README.md <<'MD'
# static-server

Serves the current folder over HTTP.

## Run

    python app.py

Then open http://localhost:8000 in your browser. The server listens on port 8000 on all interfaces.
MD
