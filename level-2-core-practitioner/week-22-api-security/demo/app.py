"""Week 22: API security
DELIBERATELY VULNERABLE under /vuln/. Practise on your own machine only.
Run:  uvicorn app:app --host 127.0.0.1 --port 8022
Never use --host 0.0.0.0. For the VM lab only: LAB_HOST=192.168.56.30 and --host 192.168.56.30
"""
import os
import time
from pydantic import BaseModel, ConfigDict
from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.responses import HTMLResponse, JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

app = FastAPI(title="Week 22: API security")
# Refuse requests that arrive under another host name (stops DNS rebinding from a web page).
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"] + [h for h in [os.getenv("LAB_HOST")] if h])

USERS = {"alice-token": {"name": "alice", "role": "user", "email": "alice@lab.test", "password_hash": "demo-hash-a"},
         "bob-token":   {"name": "bob",   "role": "user", "email": "bob@lab.test",   "password_hash": "demo-hash-b"}}
ORDERS = {101: {"owner": "alice", "item": "router", "address": "1 Alice Road"},
          102: {"owner": "bob",   "item": "switch", "address": "2 Bob Street"}}

def who(request: Request):
    u = USERS.get(request.headers.get("authorization", "").removeprefix("Bearer "))
    if not u:
        raise HTTPException(401, "who are you?")
    return u

# ---- BOLA: Broken Object Level Authorization ----
@app.get("/api/vuln/orders/{oid}")
def vuln_order(oid: int, u=Depends(who)):
    if oid not in ORDERS: raise HTTPException(404, "not found")
    return ORDERS[oid]                                                   # logged in, but is it yours?

@app.get("/api/safe/orders/{oid}")
def safe_order(oid: int, u=Depends(who)):
    o = ORDERS.get(oid)
    if not o or o["owner"] != u["name"]: raise HTTPException(404, "not found")
    return o

# ---- too much data, and mass assignment ----
@app.get("/api/vuln/me")
def vuln_me(u=Depends(who)):
    return u                                                             # the whole record

@app.get("/api/safe/me")
def safe_me(u=Depends(who)):
    return {k: u[k] for k in ("name", "email")}

@app.patch("/api/vuln/me")
def vuln_update(body: dict, u=Depends(who)):
    u.update(body)                                                       # any field, including role
    return {"name": u["name"], "role": u["role"]}

class Profile(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: str

@app.patch("/api/safe/me")
def safe_update(body: Profile, u=Depends(who)):
    u["email"] = body.email
    return {"name": u["name"], "role": u["role"], "email": u["email"]}

# ---- rate limit ----
HITS = {}

@app.post("/api/vuln/pin")
def vuln_pin(pin: str):
    return {"correct": pin == "0042"}

@app.post("/api/safe/pin")
def safe_pin(pin: str, request: Request):
    key, now = request.client.host, time.time()
    HITS[key] = [t for t in HITS.get(key, []) if now - t < 60]
    if len(HITS[key]) >= 5:
        raise HTTPException(429, "too many tries, wait a minute")
    HITS[key].append(now)
    return {"correct": pin == "0042"}
