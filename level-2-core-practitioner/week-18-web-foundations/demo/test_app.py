"""Proves each flaw exists under /vuln/ and is closed under /safe/.  Run:  python3 test_app.py"""
from fastapi.testclient import TestClient
from app import app

c = TestClient(app)
failed = []

def check(name, ok):
    print("PASS" if ok else "FAIL", name)
    if not ok:
        failed.append(name)

r = c.post("/vuln/login"); check("vuln cookie has no HttpOnly", "httponly" not in r.headers["set-cookie"].lower())
r = c.post("/safe/login"); h = r.headers["set-cookie"].lower()
check("safe cookie is HttpOnly, Secure, SameSite=strict", all(x in h for x in ("httponly", "secure", "samesite=strict")))
check("made-up session is refused", TestClient(app).get("/me", cookies={"session": "guess"}).status_code == 401)
check("safe page sends a Content-Security-Policy", "content-security-policy" in c.get("/safe/page").headers)
check("foreign host name is refused", c.get("/", headers={"host": "evil.example"}).status_code == 400)

raise SystemExit(1 if failed else 0)
