"""Week 21: authentication, JWT and sessions
DELIBERATELY VULNERABLE under /vuln/. Practise on your own machine only.
Run:  uvicorn app:app --host 127.0.0.1 --port 8021
Never use --host 0.0.0.0. For the VM lab only: LAB_HOST=192.168.56.30 and --host 192.168.56.30
"""
import os
import base64
import json
import secrets
import time
import jwt
from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.responses import HTMLResponse, JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

app = FastAPI(title="Week 21: authentication, JWT and sessions")
# Refuse requests that arrive under another host name (stops DNS rebinding from a web page).
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"] + [h for h in [os.getenv("LAB_HOST")] if h])

STRONG = secrets.token_bytes(32)          # new on every start; a real service keeps it in a secret store

def bearer(request: Request):
    return request.headers.get("authorization", "").removeprefix("Bearer ")

# ---- JWT: JSON Web Token ----
@app.post("/vuln/token")
def vuln_token():
    return {"token": jwt.encode({"sub": "alice", "role": "user"}, "secret", algorithm="HS256")}   # guessable key, no expiry

@app.get("/vuln/admin")
def vuln_admin(token: str = Depends(bearer)):
    try:
        claims = jwt.decode(token, options={"verify_signature": False})   # reads, never checks
    except jwt.PyJWTError:
        raise HTTPException(401, "not a token")
    if claims.get("role") != "admin":
        raise HTTPException(403, "admins only")
    return {"welcome": claims.get("sub")}

@app.post("/safe/token")
def safe_token():
    now = int(time.time())
    return {"token": jwt.encode({"sub": "alice", "role": "user", "iss": "lab", "aud": "lab-api", "iat": now, "exp": now + 300}, STRONG, algorithm="HS256")}

@app.get("/safe/admin")
def safe_admin(token: str = Depends(bearer)):
    try:
        claims = jwt.decode(token, STRONG, algorithms=["HS256"], issuer="lab", audience="lab-api",
                            options={"require": ["exp", "sub"]})
    except jwt.PyJWTError as e:
        raise HTTPException(401, f"rejected: {type(e).__name__}")
    if claims.get("role") != "admin":
        raise HTTPException(403, "admins only")
    return {"welcome": claims["sub"]}

# ---- sessions ----
SESSIONS = {}                             # session id -> user or None

@app.get("/visit")
def visit():
    sid = secrets.token_urlsafe(16); SESSIONS[sid] = None
    return {"session": sid}

@app.post("/vuln/login")
def vuln_login(session: str):
    SESSIONS[session] = "alice"                                          # keeps the id it was given (fixation)
    return {"session": session}

@app.post("/safe/login")
def safe_login(session: str):
    SESSIONS.pop(session, None)                                          # throw the old id away
    sid = secrets.token_urlsafe(32); SESSIONS[sid] = "alice"
    return {"session": sid}

@app.post("/safe/logout")
def safe_logout(session: str):
    SESSIONS.pop(session, None)
    return {"logged_out": True}

@app.get("/whoami")
def whoami(session: str):
    if not SESSIONS.get(session):
        raise HTTPException(401, "not logged in")
    return {"you_are": SESSIONS[session]}
