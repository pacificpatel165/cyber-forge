# Week 5 · PKI, certificates and TLS — Theory

👉 **[Visual recap](visual-lesson.html)**: one story, the diagrams and quick patterns. Open it in a browser or with Live Preview.

> 45 minutes, Monday. Week 4 made you *use* keys and watch a handshake. This week is about **trust**: how a stranger's public key becomes one your machine will accept — and all the ways that can go wrong. Everything maps to something you already lived with NETCONF-over-TLS and device management.

---

## Contents

- [The one problem PKI solves](#the-one-problem-pki-solves)
- [What a certificate actually is](#what-a-certificate-actually-is)
- [The chain of trust (the heart of this week)](#the-chain-of-trust-the-heart-of-this-week)
- [What "verify" actually checks (the algorithm)](#what-verify-actually-checks-the-algorithm)
- [Revocation — when "valid until" isn't enough](#revocation--when-valid-until-isnt-enough)
- [What's current vs broken (2026)](#whats-current-vs-broken-2026)
- [The through-line](#the-through-line)

---

## The one problem PKI solves

Public-key crypto lets anyone encrypt to your public key or verify your signature. But a public key is just a number — it doesn't say **whose** it is. If an attacker hands you *their* public key and claims it's your router's, you'll happily set up an encrypted channel… to the attacker. **PKI (Public Key Infrastructure)** is the machinery that answers *"does this public key really belong to who it claims?"* — by having a trusted third party vouch for it with a signature.

## What a certificate actually is

A **certificate** (the standard is **X.509**) is a small signed document that binds **an identity** to **a public key**. The fields that matter:

- **Subject** — who this cert is *for* (e.g. `CN=lab.local`). Modern TLS ignores CN for hostnames and uses the **SAN (Subject Alternative Name)** list instead.
- **Issuer** — who signed it (the CA).
- **Validity** — `notBefore` / `notAfter` dates.
- **Public key** — the key being vouched for.
- **Serial number** — unique per issuer; used for revocation.
- **Extensions** — the rules that decide how the cert may be used:
  - **basicConstraints**: `CA:TRUE` (may sign other certs) or `CA:FALSE` (a leaf — may not). `pathlen` caps how many CAs can sit below it.
  - **keyUsage**: `keyCertSign` (a CA), `digitalSignature`/`keyEncipherment` (a server).
  - **extendedKeyUsage (EKU)**: `serverAuth`, `clientAuth`, `codeSigning` — the *purpose*.
  - **SAN**: the DNS names / IP addresses the cert is valid for.
- **Signature** — the issuer's signature over all of the above. Change one byte and the signature breaks.

## The chain of trust (the heart of this week)

Nobody signs every server cert with the root key — that key is too precious to keep online, and if it leaked you'd have to replace *every* trust store on earth. So real PKI is a **chain**:

```
Root CA  (self-signed, offline, in your trust store)
   └─ signs →  Intermediate / Issuing CA  (online, does the day-to-day signing)
                   └─ signs →  Leaf / end-entity cert  (your server: lab.local)
```

- Your system ships with a **trust store** — a set of **root CAs** it trusts implicitly (on Ubuntu: `/etc/ssl/certs`, from the `ca-certificates` package).
- To trust a leaf, a verifier **walks the chain upward**: leaf → intermediate → root, checking each signature, until it lands on a root already in the trust store. If every link checks out **and** every cert is in-date **and** each issuer was actually allowed to be a CA, the leaf is trusted.
- This is why a server must present **leaf + intermediate(s)** — if it sends only the leaf, the client can't build the path and you get the classic **`unable to get local issuer certificate`**.

*Your NETCONF-over-TLS analogy:* the NMS (manager) is the "client" with a trust store; each managed device presents its cert; the device must present its full chain or the NMS rejects it. Mutual TLS adds the reverse — the device also validates the manager's client cert (`clientAuth`).

## What "verify" actually checks (the algorithm)

When `openssl verify` (or a browser) validates a cert, it checks, roughly in order:

1. **Signatures chain** up to a trusted root (path building).
2. Every cert is **within its validity window** (not expired, not yet valid).
3. Each non-leaf has **basicConstraints CA:TRUE** and the right **keyUsage** (`keyCertSign`) — a leaf can't masquerade as a CA.
4. **pathlen** isn't exceeded.
5. (For TLS) the hostname matches a **SAN** entry.
6. The cert isn't **revoked** (CRL / OCSP — next section).

Break any one and validation fails with a *specific* error. This week's lab is about **causing each failure on purpose** and reading the exact message — because in the field, that message *is* the diagnosis.

## Revocation — when "valid until" isn't enough

A cert might need to die before its `notAfter` (key stolen, server decommissioned). Two mechanisms:

- **CRL (Certificate Revocation List)** — the CA publishes a signed list of revoked serial numbers; clients download it periodically.
- **OCSP (Online Certificate Status Protocol)** — the client asks the CA "is serial X still good?" in real time. **OCSP stapling** has the *server* fetch and attach a fresh OCSP response so the client doesn't have to call the CA.

Revocation is famously weak (clients often "fail open" if they can't reach the CA), which is why short-lived certs and automation (ACME / Let's Encrypt, ~90-day certs) are winning. You'll meet this hands-on in a later week; this week it's concept-level.

## What's current vs broken (2026)

- **Hostname:** SAN ✔ · CN-only ✘ (browsers ignore CN since ~2017).
- **Signature algorithm:** SHA-256+ ✔ · **SHA-1 / MD5-signed certs** ✘ (forgeable).
- **Key size:** RSA-2048+ / ECDSA P-256 ✔ · RSA-1024 ✘.
- **Validity:** short-lived + automated renewal ✔ · multi-year manual certs ✘ (public TLS is capped at ~398 days and dropping).
- **Trust:** a real root + intermediate ✔ · self-signed leaf in production ✘.

## The through-line

Week 4 was "the maths of keys." Week 5 is "the **trust** around keys." In Level 2 you'll *attack* weak PKI (SHA-1 collisions, hostname-check bypasses, missing-chain misconfigs) and in Level 5 you'll design the certificate strategy for NetMind's device fleet — internal CA, cert rotation, mutual TLS. Learn to read a chain and read a validation error, and most TLS incidents stop being mysterious.
