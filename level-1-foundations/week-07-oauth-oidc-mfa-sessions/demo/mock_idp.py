#!/usr/bin/env python3
"""Minimal mock OpenID Connect provider for the Week 7 lab — NOT for production.
Implements just enough of authorization-code + PKCE (and client_credentials) to run
the flow with curl:
  GET  /.well-known/openid-configuration   discovery document
  GET  /jwks                               public signing key (RS256)
  GET  /authorize?...&code_challenge=...    auto-consents, 302-redirects with ?code=
  POST /token   (code + code_verifier)      verifies PKCE, returns access/id/refresh tokens
  POST /token   (grant_type=client_credentials)  machine-to-machine token (no user)
  GET  /userinfo  (Bearer access_token)     verifies the token, returns claims
  GET  /login                               sets a hardened session cookie (Part D)
"""
import json, time, base64, hashlib, secrets, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization

ISS = "http://127.0.0.1:9000"
KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
PRIV = KEY.private_bytes(serialization.Encoding.PEM,
        serialization.PrivateFormat.TraditionalOpenSSL, serialization.NoEncryption())
PUB  = KEY.public_key()
PUB_PEM = PUB.public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
KID = "mock-key-1"
CODES = {}

def b64u(b): return base64.urlsafe_b64encode(b).rstrip(b"=").decode()
def jwks():
    n = PUB.public_numbers()
    return {"keys":[{"kty":"RSA","use":"sig","kid":KID,"alg":"RS256",
        "n": b64u(n.n.to_bytes((n.n.bit_length()+7)//8,"big")),
        "e": b64u(n.e.to_bytes((n.e.bit_length()+7)//8,"big"))}]}
def mkjwt(c): return jwt.encode(c, PRIV, algorithm="RS256", headers={"kid":KID})

class H(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def _send(self, code, obj, headers=None):
        body = obj.encode() if isinstance(obj,str) else json.dumps(obj,indent=2).encode()
        self.send_response(code); self.send_header("Content-Type","application/json")
        for k,v in (headers or {}).items(): self.send_header(k,v)
        self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        u=urllib.parse.urlparse(self.path); q=urllib.parse.parse_qs(u.query)
        if u.path=="/.well-known/openid-configuration":
            self._send(200,{"issuer":ISS,"authorization_endpoint":ISS+"/authorize",
                "token_endpoint":ISS+"/token","userinfo_endpoint":ISS+"/userinfo",
                "jwks_uri":ISS+"/jwks","code_challenge_methods_supported":["S256"],
                "grant_types_supported":["authorization_code","refresh_token","client_credentials"]})
        elif u.path=="/jwks": self._send(200,jwks())
        elif u.path=="/authorize":
            code=secrets.token_urlsafe(16)
            CODES[code]={"ch":q.get("code_challenge",[""])[0],"scope":q.get("scope",["openid"])[0],
                         "cid":q.get("client_id",["lab-client"])[0],"nonce":q.get("nonce",[""])[0]}
            red=q.get("redirect_uri",[""])[0]; st=q.get("state",[""])[0]
            self._send(302,"",{"Location":red+"?code="+code+(("&state="+st) if st else "")})
        elif u.path=="/userinfo":
            a=self.headers.get("Authorization",""); tok=a[7:] if a.startswith("Bearer ") else ""
            try:
                c=jwt.decode(tok,PUB_PEM,algorithms=["RS256"],audience="device-api",issuer=ISS)
                self._send(200,{"sub":c["sub"],"name":"Alice Example","email":"alice@example.com","scope":c.get("scope")})
            except Exception as e: self._send(401,{"error":"invalid_token","detail":str(e)})
        elif u.path=="/login":
            sid=secrets.token_urlsafe(18)
            self._send(200,{"ok":True,"msg":"session started (look at the hardened Set-Cookie header)"},
                {"Set-Cookie":"sid=%s; Max-Age=900; Path=/; Secure; HttpOnly; SameSite=Strict"%sid})
        else: self._send(404,{"error":"not_found"})
    def do_POST(self):
        if urllib.parse.urlparse(self.path).path!="/token": self._send(404,{"error":"not_found"}); return
        body=self.rfile.read(int(self.headers.get("Content-Length","0"))).decode()
        p=urllib.parse.parse_qs(body); g=lambda k:p.get(k,[""])[0]
        if g("grant_type")=="client_credentials":
            now=int(time.time())
            self._send(200,{"token_type":"Bearer","expires_in":300,"scope":g("scope") or "device:read",
                "access_token":mkjwt({"iss":ISS,"sub":g("client_id") or "nms-service","aud":"device-api",
                    "scope":g("scope") or "device:read","iat":now,"exp":now+300})}); return
        rec=CODES.pop(g("code"),None)
        if not rec: self._send(400,{"error":"invalid_grant","detail":"unknown or already-used code"}); return
        if b64u(hashlib.sha256(g("code_verifier").encode()).digest())!=rec["ch"]:
            self._send(400,{"error":"invalid_grant","detail":"PKCE code_verifier does not match code_challenge"}); return
        now=int(time.time())
        self._send(200,{"token_type":"Bearer","expires_in":300,"scope":rec["scope"],
            "access_token":mkjwt({"iss":ISS,"sub":"alice","aud":"device-api","scope":rec["scope"],"iat":now,"exp":now+300}),
            "id_token":   mkjwt({"iss":ISS,"sub":"alice","aud":rec["cid"],"nonce":rec["nonce"],"email":"alice@example.com","iat":now,"exp":now+300}),
            "refresh_token":secrets.token_urlsafe(24)})

if __name__=="__main__":
    HTTPServer(("127.0.0.1",9000),H).serve_forever()
