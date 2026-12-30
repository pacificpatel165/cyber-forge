"""Proves each flaw exists under /vuln/ and is closed under /safe/.  Run:  python3 test_app.py"""
from fastapi.testclient import TestClient
from app import app

c = TestClient(app)
failed = []

def check(name, ok):
    print("PASS" if ok else "FAIL", name)
    if not ok:
        failed.append(name)

p = "<b>bold</b>"
check("vuln page returns raw markup", p in c.get("/vuln/hello", params={"name": p}).text)
check("safe page escapes it", "&lt;b&gt;" in c.get("/safe/hello", params={"name": p}).text)
token = c.post("/login").json()["csrf_token"]
check("vuln transfer needs only the cookie", c.post("/vuln/transfer", data={"amount": 10}).status_code == 200)
check("safe transfer needs the token", c.post("/safe/transfer", data={"amount": 10}).status_code == 403)
check("safe transfer works with it", c.post("/safe/transfer", data={"amount": 10, "csrf_token": token}).status_code == 200)
X = {"X-Lab": "yes"}
check("vuln fetch reaches the internal page", "internal-only" in c.get("/vuln/fetch", params={"url": "http://127.0.0.1:9020/admin"}, headers=X).json()["body"])
check("safe fetch refuses a URL", c.get("/safe/fetch", params={"name": "http://127.0.0.1:9020/admin"}, headers=X).status_code == 400)

raise SystemExit(1 if failed else 0)
