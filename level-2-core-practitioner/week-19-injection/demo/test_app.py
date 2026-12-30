"""Proves each flaw exists under /vuln/ and is closed under /safe/.  Run:  python3 test_app.py"""
from fastapi.testclient import TestClient
from app import app

c = TestClient(app)
failed = []

def check(name, ok):
    print("PASS" if ok else "FAIL", name)
    if not ok:
        failed.append(name)

q = "x' OR '1'='1"
check("vuln search leaks every row", len(c.get("/vuln/users", params={"name": q}).json()["rows"]) == 3)
check("safe search returns nothing", c.get("/safe/users", params={"name": q}).json()["rows"] == [])
check("vuln login is bypassed", c.post("/vuln/login", params={"name": "admin' --", "password": "x"}).json()["logged_in"][0] == "admin")
check("safe login is not", c.post("/safe/login", params={"name": "admin' --", "password": "x"}).json()["logged_in"] is None)
X = {"X-Lab": "yes"}
check("vuln lookup runs a second command", "INJECTED" in c.get("/vuln/lookup", params={"host": "a; echo INJ''ECTED"}, headers=X).json()["output"])
check("safe lookup refuses it", c.get("/safe/lookup", params={"host": "a; echo x"}, headers=X).status_code == 400)
check("command route needs the lab header", c.get("/vuln/lookup", params={"host": "a"}).status_code == 403)

raise SystemExit(1 if failed else 0)
