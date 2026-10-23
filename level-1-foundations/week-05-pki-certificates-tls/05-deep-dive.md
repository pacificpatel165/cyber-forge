# Week 5 · PKI, certificates and TLS — Deep dive

> One sitting, ~40 min. The mechanism under the lab (how verification *really* works and how revocation/transparency fit), then the AI/ML angle. Links are **optional** — skim now, follow later.

## Path building — the part that's harder than it looks

"Walk leaf → intermediate → root" sounds simple, but real verifiers do **path building**, which is a small search problem:

- A server may send certs **out of order**, send **extra** certs, or omit one.
- A leaf can often chain **more than one way** (cross-signed intermediates — the famous case was Let's Encrypt's leaf chaining either to its own ISRG root *or*, for old Android devices, cross-signed via IdenTrust's `DST Root CA X3`).
- So the verifier tries to **build a path** from the leaf to *any* trusted root, using the certs presented **plus** anything in its trust store, honouring validity, basicConstraints, pathlen, key usage, and **name constraints** (a corporate root can be constrained to only issue for `*.example.com`).

The lesson from Week 5's lab: a single error code (`20`) can mean "chain genuinely untrusted" **or** "chain just wasn't supplied." Path building is why — the verifier couldn't *construct* a valid path, and it doesn't always tell you which link was missing. That's why `s_client -showcerts` (look at what's actually presented) beats guessing.

## Revocation, honestly

A cert says "valid until `notAfter`." Revocation is how you kill it early:

- **CRL (Certificate Revocation List):** the CA publishes a signed list of revoked **serial numbers**. Simple, but lists grow large and clients cache them, so revocation can lag by hours or days.
- **OCSP (Online Certificate Status Protocol):** the client asks "is serial X good?" live. Lower latency, but it leaks which sites you visit to the CA and adds a network round-trip.
- **OCSP stapling:** the *server* fetches a signed OCSP response periodically and **staples** it to the handshake, so the client gets fresh status with no extra call and no privacy leak.

The uncomfortable truth: browsers mostly **fail open** — if the CRL/OCSP responder is unreachable, they treat the cert as valid rather than block the user. An attacker who can block the revocation check can therefore keep using a revoked cert. The industry's answer is **not better revocation but shorter certificates** (ACME / Let's Encrypt, ~90 days and dropping to ~47) — a cert that lives a week barely needs revoking — plus **pushed revocation sets** (Mozilla's CRLite, Chrome's CRLSets) that ship a compressed "known-bad" set to the client out-of-band.

## Certificate Transparency — detection, not prevention

PKI can't *stop* a CA from mis-issuing a cert for your domain (it happened: DigiNotar, 2011, forged `*.google.com`). **Certificate Transparency (CT)** makes it **detectable**: every publicly-trusted cert must be logged to append-only, publicly-auditable **CT logs**, and browsers reject certs that aren't. So you can **monitor CT logs for your own domains** and spot a cert you never requested, or a **lookalike** domain someone just certified for phishing. Pair it with **CAA (Certification Authority Authorization)** DNS records, which declare *which* CAs are allowed to issue for your domain — a second, preventive control.

## The AI/ML angle — certificates as a detection surface

This is where Week 5 connects to your telemetry/ML background. Certificates and CT logs are a rich, mostly-public feature stream:

- **CT-log monitoring for phishing & brand abuse.** CT logs are a firehose of every cert issued. Models score newly-issued domains for **homoglyph / typosquat** similarity to protected brands, newness, and registrar/issuer risk — flagging `cyberf0rge.com` minutes after someone certs it, before the phishing campaign launches.
- **Mis-issuance / rogue-CA detection.** Watch CT for certs on *your* domains from issuers you don't use, or sudden spikes in issuance — the DigiNotar signal, automated.
- **Certificate-feature anomaly detection on the wire.** Even without decrypting TLS (Week 4's theme), the cert the server presents is visible in the handshake. Features — self-signed, free/short-lived issuer, SAN count, validity length, odd EKU, JA3 + cert combination — feed models that flag malware command-and-control and interception boxes. Short-lived self-signed certs on a server that *should* have a CA-issued one is a classic high-signal indicator.

**Honest caveat:** these are **signals for triage, not verdicts** — plenty of legitimate services use free short-lived certs now, and lookalike scoring has false positives. Same "enumerate then judge" discipline as Week 2's threat-model triage: the model ranks, a human (or a Level-3 pipeline you'll build) decides.

## Optional links (follow on a revisit)
- [badssl.com](https://badssl.com) — every certificate failure as a live, safe endpoint (expired, wrong-host, self-signed, untrusted-root).
- [crt.sh](https://crt.sh) — search Certificate Transparency logs; type your own domain and see every cert ever issued for it.
- `man 1 openssl-verification-options` — the full list of `openssl verify` error codes and what each means (read on your WSL Ubuntu).
- The Illustrated X.509 Certificate (phil.nz) — a field-by-field annotated certificate.
