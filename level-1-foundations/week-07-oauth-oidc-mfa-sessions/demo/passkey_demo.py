#!/usr/bin/env python3
"""Why a passkey (WebAuthn/FIDO2) is phishing-resistant — in ~30 lines.
A passkey is an asymmetric keypair: the private key never leaves the device, the
site stores only the PUBLIC key, and login is a SIGNED CHALLENGE bound to the site's
ORIGIN. A phishing site gets a signature that won't verify for the real origin.
"""
import os
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes
from cryptography.exceptions import InvalidSignature

priv = ec.generate_private_key(ec.SECP256R1())   # stays on the device
pub  = priv.public_key()                          # the site stored this at registration

def login(server_origin, challenge, origin_browser_is_on):
    signed = priv.sign(challenge + origin_browser_is_on.encode(), ec.ECDSA(hashes.SHA256()))
    try:
        pub.verify(signed, challenge + server_origin.encode(), ec.ECDSA(hashes.SHA256()))
        return "ACCEPTED"
    except InvalidSignature:
        return "REJECTED (origin mismatch — phishing defeated)"

real = "https://bank.example"; chal = os.urandom(32)
print("legit login  (browser on the real site) :", login(real, chal, real))
print("phished login (browser on a lookalike)  :", login(real, chal, "https://bank.evil.example"))
