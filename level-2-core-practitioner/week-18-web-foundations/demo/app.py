"""Week 18: HTTP, cookies and sessions
DELIBERATELY VULNERABLE under /vuln/. Practise on your own machine only.
Run:  uvicorn app:app --host 127.0.0.1 --port 8018
Never use --host 0.0.0.0. For the VM lab only: LAB_HOST=192.168.56.30 and --host 192.168.56.30
"""
import os
import secrets
from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.responses import HTMLResponse, JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

app = FastAPI(title="Week 18: HTTP, cookies and sessions")
# Refuse requests that arrive under another host name (stops DNS rebinding from a web page).
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"] + [h for h in [os.getenv("LAB_HOST")] if h])

SESSIONS = {}                      # session id -> user name (memory only)

@app.get("/")
def home():
    return {"hello": "web lab"}

@app.get("/echo")
def echo(request: Request):
    """Show what the server receives: the client controls every part of it."""
    return {"method": request.method, "path": request.url.path, "query": dict(request.query_params),
            "user_agent": request.headers.get("user-agent")}

def new_session(user):
    sid = secrets.token_urlsafe(32)
    SESSIONS[sid] = user
    return sid

@app.post("/vuln/login")
def vuln_login(user: str = "alice"):
    r = JSONResponse({"logged_in": user})
    r.set_cookie("session", new_session(user), samesite=None)            # no HttpOnly, no SameSite
    return r

@app.post("/safe/login")
def safe_login(user: str = "alice"):
    r = JSONResponse({"logged_in": user})
    r.set_cookie("session", new_session(user), httponly=True, secure=True, samesite="strict", max_age=900)
    return r

@app.get("/me")
def me(request: Request):
    user = SESSIONS.get(request.cookies.get("session", ""))
    if not user:
        raise HTTPException(401, "no valid session")
    return {"you_are": user}

@app.get("/vuln/page", response_class=HTMLResponse)
def vuln_page():
    return "<h1>page without protective headers</h1>"

@app.get("/safe/page")
def safe_page():
    return HTMLResponse("<h1>page with protective headers</h1>", headers={
        "Content-Security-Policy": "default-src 'self'", "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY", "Referrer-Policy": "no-referrer"})
