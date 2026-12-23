"""Serve the site at http://127.0.0.1:<port>/Portfolio/ (as GitHub Pages does) until stopped.

    python tools/serve.py 8000"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _site import serve  # noqa: E402

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    with serve(port) as url:
        print("serving", url, flush=True)
        while True:
            time.sleep(3600)
