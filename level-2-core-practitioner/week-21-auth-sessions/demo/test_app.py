"""Proves each flaw exists under /vuln/ and is closed under /safe/.  Run:  python3 test_app.py"""
from fastapi.testclient import TestClient
from app import app

c = TestClient(app)
failed = []

def check(name, ok):
    print("PASS" if ok else "FAIL", name)
    if not ok:
        failed.append(name)

import jwt
forged = jwt.encode({"sub": "mallory", "role": "admin"}, "wrong-key-wrong-key-wrong-key-32b", algorithm="HS256")
A = {"Authorization": "Bearer " + forged}
check("vuln admin accepts a forged token", c.get("/vuln/admin", headers=A).status_code == 200)
check("safe admin rejects it", c.get("/safe/admin", headers=A).status_code == 401)
sid = c.get("/visit").json()["session"]
c.post("/vuln/login", params={"session": sid})
check("vuln login keeps the old id", c.get("/whoami", params={"session": sid}).status_code == 200)
sid = c.get("/visit").json()["session"]; new = c.post("/safe/login", params={"session": sid}).json()["session"]
check("safe login changes the id", new != sid and c.get("/whoami", params={"session": sid}).status_code == 401)
c.post("/safe/logout", params={"session": new})
check("logout really ends it", c.get("/whoami", params={"session": new}).status_code == 401)

raise SystemExit(1 if failed else 0)
