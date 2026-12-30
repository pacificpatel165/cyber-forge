"""Week 20: XSS, CSRF and SSRF
DELIBERATELY VULNERABLE under /vuln/. Practise on your own machine only.
Run:  uvicorn app:app --host 127.0.0.1 --port 8020
Never use --host 0.0.0.0. For the VM lab only: LAB_HOST=192.168.56.30 and --host 192.168.56.30
"""
import os
import html
import secrets
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
from fastapi import Form
from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.responses import HTMLResponse, JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

app = FastAPI(title="Week 20: XSS, CSRF and SSRF")
# Refuse requests that arrive under another host name (stops DNS rebinding from a web page).
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"] + [h for h in [os.getenv("LAB_HOST")] if h])


def lab_only(request: Request):
    """A web page in your browser cannot add this header to another site without permission, so it cannot drive these routes."""
    if request.headers.get("x-lab") != "yes":
        raise HTTPException(403, "add the header  X-Lab: yes")

# ---- XSS: Cross-Site Scripting ----
@app.get("/vuln/hello", response_class=HTMLResponse)
def vuln_hello(name: str = "you"):
    return f"<h1>Hello {name}</h1>"                                      # input becomes page code

@app.get("/safe/hello")
def safe_hello(name: str = "you"):
    return HTMLResponse(f"<h1>Hello {html.escape(name)}</h1>",
                        headers={"Content-Security-Policy": "default-src 'self'"})

# ---- CSRF: Cross-Site Request Forgery ----
SESSIONS = {}                      # session id -> {"balance": int, "csrf": token}

@app.post("/login")
def login():
    sid, token = secrets.token_urlsafe(24), secrets.token_urlsafe(24)
    SESSIONS[sid] = {"balance": 100, "csrf": token}
    r = JSONResponse({"csrf_token": token, "balance": 100})
    r.set_cookie("session", sid, httponly=True, samesite="lax")
    return r

def current(request: Request):
    s = SESSIONS.get(request.cookies.get("session", ""))
    if not s:
        raise HTTPException(401, "log in first")
    return s

@app.post("/vuln/transfer")
def vuln_transfer(amount: int = Form(...), s=Depends(current)):
    s["balance"] -= amount                                               # the cookie alone is enough
    return {"balance": s["balance"]}

@app.post("/safe/transfer")
def safe_transfer(amount: int = Form(...), csrf_token: str = Form(""), s=Depends(current)):
    if not secrets.compare_digest(csrf_token, s["csrf"]):
        raise HTTPException(403, "missing or wrong CSRF token")
    if not 0 < amount <= s["balance"]:
        raise HTTPException(400, "bad amount")
    s["balance"] -= amount
    return {"balance": s["balance"]}

# ---- SSRF: Server-Side Request Forgery ----
INTERNAL_PORT = 9020

class Internal(BaseHTTPRequestHandler):
    """Stands for a service that only the web server is meant to reach."""
    def do_GET(self):
        body = b"internal-only: demo-db-password=NOT-A-REAL-SECRET" if self.path == "/admin" else b"status: ok"
        self.send_response(200); self.end_headers(); self.wfile.write(body)
    def log_message(self, *a): pass

def start_internal():
    try:
        srv = ThreadingHTTPServer(("127.0.0.1", INTERNAL_PORT), Internal)
    except OSError:
        return                                                           # already running
    threading.Thread(target=srv.serve_forever, daemon=True).start()
start_internal()

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect)

def get(url):
    with opener.open(url, timeout=3) as r:
        return r.read(500).decode(errors="replace")

@app.get("/vuln/fetch", dependencies=[Depends(lab_only)])
def vuln_fetch(url: str):
    u = urlsplit(url)
    if u.scheme != "http" or u.hostname != "127.0.0.1":                  # lab fence: this machine only
        raise HTTPException(400, "the lab only fetches http://127.0.0.1")
    return {"body": get(url)}                                            # any port, any path

ALLOWED = {"status": f"http://127.0.0.1:{INTERNAL_PORT}/status"}

@app.get("/safe/fetch", dependencies=[Depends(lab_only)])
def safe_fetch(name: str):
    if name not in ALLOWED:                                              # caller picks a name, never a URL
        raise HTTPException(400, "unknown target")
    return {"body": get(ALLOWED[name])}
