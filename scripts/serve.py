"""Preview the static copy without exposing archive/ or repository files."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from functools import partial
import os

SITE=Path(__file__).resolve().parents[1]/'site'
port=int(os.environ.get('PORT','4173'))
print(f'Preview: http://127.0.0.1:{port}',flush=True)
ThreadingHTTPServer(('127.0.0.1',port),partial(SimpleHTTPRequestHandler,directory=str(SITE))).serve_forever()
