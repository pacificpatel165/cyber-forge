"""Proves each flaw exists under /vuln/ and is closed under /safe/.  Run:  python3 test_app.py"""
from fastapi.testclient import TestClient
from app import app

c = TestClient(app)
failed = []

def check(name, ok):
    print("PASS" if ok else "FAIL", name)
    if not ok:
        failed.append(name)

A = {"Authorization": "Bearer alice-token"}
check("vuln API shows Bob's order to Alice", c.get("/api/vuln/orders/102", headers=A).json()["owner"] == "bob")
check("safe API hides it", c.get("/api/safe/orders/102", headers=A).status_code == 404)
check("safe API still shows her own", c.get("/api/safe/orders/101", headers=A).status_code == 200)
check("vuln profile leaks the hash", "password_hash" in c.get("/api/vuln/me", headers=A).json())
check("safe profile does not", "password_hash" not in c.get("/api/safe/me", headers=A).json())
check("safe update refuses role", c.patch("/api/safe/me", headers=A, json={"email": "a@lab.test", "role": "admin"}).status_code == 422)
check("vuln update accepts role", c.patch("/api/vuln/me", headers=A, json={"role": "admin"}).json()["role"] == "admin")
codes = [c.post("/api/safe/pin", params={"pin": "1111"}).status_code for _ in range(7)]
check("sixth try is limited", codes[:5] == [200] * 5 and codes[5:] == [429, 429])

raise SystemExit(1 if failed else 0)
