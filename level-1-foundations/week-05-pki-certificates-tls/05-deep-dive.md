# Week 5 · PKI, certificates and TLS — Deep dive

> One sitting, ~40 min. The mechanism under the lab (how verification *really* works and how revocation/transparency fit), then the AI/ML angle. Links are **optional** — skim now, follow later.

## HTTPS in the browser — one real certificate, end to end

Open `https://www.netacad.com` and *nothing new happens* versus your Week 5 lab: same TLS client/server handshake, same chain validation. The browser is the **client** (`openssl s_client`); netacad's web server is the **server** (`openssl s_server`). Only the trust anchor differs — you didn't make the root, it was already in your browser.

![How a browser validates https://www.netacad.com in PKI terms](img/https-in-browser.svg)


### The full sequence — what runs before the arrows, and who sends ClientHello

A subtlety worth nailing: **ClientHello is sent by the *client* (the browser), not the server** — and it's not even the first thing on the wire. Before any TLS byte is exchanged, two non-TLS steps run:

1. **DNS lookup.** The browser asks a DNS resolver "what IP is `www.netacad.com`?" and gets back an address. (Your lab skipped this — you connected straight to `127.0.0.1`.)
2. **TCP 3-way handshake.** The browser opens a TCP socket to that IP on **port 443**: `SYN → SYN-ACK → ACK`. Now there's a reliable byte pipe, but *still no encryption and no certificates*.

Only once the socket is open does TLS begin, and the **client speaks first**:

| # | Who → Who | Message | What's in it |
|---|---|---|---|
| 1 | **client → server** | **ClientHello** | TLS versions + cipher suites it supports, and its **ephemeral key share** (for ECDHE). **No certificate.** |
| 2 | **server → client** | **ServerHello** + **Certificate** | the server's chosen cipher + key share, then its **leaf + intermediate** certs (this is where the chain arrives) |
| 3 | client (local) | — | browser **verifies** the chain against its trust store (the whole Step 3 box below) |
| 4 | both (local) | — | each side mixes its own private share with the other's public share → same **AES-GCM session key**; `Finished`; encrypted traffic flows |

So the name is the trap: **Client**Hello = from the client, **Server**Hello = from the server. The server never sends a "ClientHello," and the certificates ride along with the *ServerHello*, step 2 — which is exactly the `openssl s_server` → `s_client` exchange you ran, just with DNS + TCP in front of it.

### The real leaf, decoded — field-for-field onto your lab

This is the actual certificate `www.netacad.com` presents, decoded with the same `openssl x509 -text` you ran in Part A:

| Field | Real value (`www.netacad.com`) | Your lab's leaf |
|---|---|---|
| **Subject CN** | `www.netacad.com` | `lab.local` |
| **Issuer** | `Amazon RSA 2048 M01` (an intermediate CA) | your `Forge Issuing CA` |
| **Serial** | `0A69B9E9…D46264` | your leaf's serial |
| **Validity** | `Jun 24 2026 → Jan 7 2027` (~6½ months) | your `-days` |
| **SAN** | `www.netacad.com, *.netacad.com, *.skillsforall.com, *.socialgoodplatform.com` | `lab.local` |
| **Key Usage** (critical) | `Digital Signature, Key Encipherment` | same |
| **Extended Key Usage** | `TLS Web Server Authentication` (serverAuth) | `serverAuth` |
| **Basic Constraints** (critical) | `CA:FALSE` | `CA:FALSE` |
| **CRL / OCSP** | `crl.r2m01.amazontrust.com` / `ocsp.r2m01.amazontrust.com` | — (none in lab) |
| **CT** | 3 embedded SCTs (logged for transparency) | — (none in lab) |

Every field is one you set by hand in the lab. A public cert is just your lab leaf with a **real CA's signature** instead of your self-made one, plus revocation pointers and CT proofs. The chain is the same 3-tier shape:

```
www.netacad.com   (leaf, CA:FALSE)              ← sent by the server
   └─ signed by  Amazon RSA 2048 M01  (intermediate, CA:TRUE)   ← sent by the server
         └─ signed by  Amazon Root CA 1  (root)   ← ALREADY in your trust store (never sent)
```

In your lab you had to type `-CAfile root.crt` to hand the client the anchor. For a public site you type nothing — **the browser's trust store *is* that `-CAfile`**, pre-filled with ~150 roots.

### Where these certificates come from

Netacad's team generated a keypair and proved to a CA that they **control the domain** — an ACME-style challenge: place a token at a DNS `TXT` record or at `http://netacad.com/.well-known/...`, which only the real domain owner can do (AWS Certificate Manager automates this for AWS-hosted domains). The CA then signs a **leaf** off its online **intermediate** (`Amazon RSA 2048 M01`). The **root** (`Amazon Root CA 1`) was placed in your OS/browser years ago by the vendor's **root program** (Mozilla, Microsoft, Apple, Chrome decide which roots ship). That's the whole supply chain: owner proves control → CA signs leaf → root was pre-trusted.

### Where they are stored on your PC / browser

Two very different things, stored in two very different ways:

| What | Stored where | Notes |
|---|---|---|
| **Root CAs** (the anchors) | **Windows:** Cert store — `certmgr.msc` → *Trusted Root Certification Authorities* (Edge + Chrome use this). **macOS:** Keychain → *System Roots* (Safari + Chrome). **Linux/WSL:** `/etc/ssl/certs` + `/usr/share/ca-certificates`, managed by `update-ca-certificates` — **the exact store your lab container trusts.** | Pre-installed, rarely changes. Adding a corporate root here is how an employer makes its TLS-inspection proxy trusted. |
| **Firefox** | Its **own** store (NSS, `cert9.db` in your profile), independent of the OS | Why a root added to Windows works in Edge/Chrome but *not* Firefox until you add it there too. Chrome is also moving to its own **Chrome Root Store**. |
| **The site's leaf + intermediate** | **Not permanently stored at all** — the server *sends them fresh every handshake* | The browser may cache intermediates, and if the server forgets to send one it fetches it from the leaf's **AIA "CA Issuers"** URL (`http://crt.r2m01.amazontrust.com/r2m01.cer` for netacad). |

So "the website has a certificate" doesn't mean your PC stored netacad's cert — it means your PC stored the **root** that vouches for it, and netacad hands over its leaf + intermediate on every visit.

### The one-line map back to your world

```
Your lab:   s_client   --trusts-->  root.crt you made        (via -CAfile root.crt, typed by hand)
Browser:    Chrome      --trusts-->  Amazon Root CA 1         (pre-installed in the trust store)
NETCONF:    the NMS     --trusts-->  your internal root CA    (you loaded it into the NMS trust store)
```

A browser validating `www.netacad.com` and your **NMS validating a device's NETCONF-over-TLS cert** are the *same operation* — device = web server, NMS = browser, your internal CA = the public CA. The only difference is who owns the root and whether the client also presents a cert (browsers normally don't; mTLS device fleets do).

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
- [The Illustrated X.509 Certificate](https://darutk.medium.com/illustrated-x-509-certificate-84aece2c5c2e) — a field-by-field annotated certificate; the clearest walk-through of how the signature/key chaining actually links leaf → intermediate → root.
