"""Week 19: SQL and command injection
DELIBERATELY VULNERABLE under /vuln/. Practise on your own machine only.
Run:  uvicorn app:app --host 127.0.0.1 --port 8019
Never use --host 0.0.0.0. For the VM lab only: LAB_HOST=192.168.56.30 and --host 192.168.56.30
"""
import os
import re
import sqlite3
import subprocess
from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.responses import HTMLResponse, JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

app = FastAPI(title="Week 19: SQL and command injection")
# Refuse requests that arrive under another host name (stops DNS rebinding from a web page).
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"] + [h for h in [os.getenv("LAB_HOST")] if h])


def lab_only(request: Request):
    """A web page in your browser cannot add this header to another site without permission, so it cannot drive these routes."""
    if request.headers.get("x-lab") != "yes":
        raise HTTPException(403, "add the header  X-Lab: yes")

db = sqlite3.connect(":memory:", check_same_thread=False)
db.executescript("""
CREATE TABLE users(name TEXT, role TEXT, password TEXT);
INSERT INTO users VALUES('alice','user','wonder'),('bob','user','builder'),('admin','admin','S3cret-demo');
""")

@app.get("/vuln/users")
def vuln_users(name: str):
    sql = f"SELECT name, role FROM users WHERE name = '{name}'"          # text glued into the query
    return {"sql": sql, "rows": db.execute(sql).fetchall()}

@app.get("/safe/users")
def safe_users(name: str):
    sql = "SELECT name, role FROM users WHERE name = ?"                  # data travels separately
    return {"sql": sql, "rows": db.execute(sql, (name,)).fetchall()}

@app.post("/vuln/login")
def vuln_login(name: str, password: str):
    row = db.execute(f"SELECT name, role FROM users WHERE name='{name}' AND password='{password}'").fetchone()
    return {"logged_in": row}

@app.post("/safe/login")
def safe_login(name: str, password: str):
    row = db.execute("SELECT name, role FROM users WHERE name=? AND password=?", (name, password)).fetchone()
    return {"logged_in": row}

@app.get("/vuln/lookup", dependencies=[Depends(lab_only)])
def vuln_lookup(host: str):
    out = subprocess.run(f"echo looking up {host}", shell=True, capture_output=True, text=True, timeout=3)
    return {"output": out.stdout}

@app.get("/safe/lookup", dependencies=[Depends(lab_only)])
def safe_lookup(host: str):
    if not re.fullmatch(r"[A-Za-z0-9.-]{1,253}", host) or host.startswith("-"):
        raise HTTPException(400, "not a host name")
    out = subprocess.run(["echo", "looking up", host], capture_output=True, text=True, timeout=3)  # no shell
    return {"output": out.stdout}
