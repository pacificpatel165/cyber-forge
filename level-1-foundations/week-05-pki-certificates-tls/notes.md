# Week 5 · PKI, certificates and TLS — my notes

<!-- Personal capture at the top: fill these in your own words as you go.
     Reference sections are below the line. -->

## My capture

### What I learned (in my own words)


### A certificate binds ___ to ___, vouched for by ___


### The chain of trust in one sentence (why the intermediate exists)


### The five validation errors (number → cause → fix)
- 10 —
- 20 —
- 62 —
- 79 —
- 18 —

### What broke / gotchas (mine)


### Follow-ups / questions for next week


---

# Glossary — abbreviations & keywords

Quick lookup for every term this week throws at you. (The maths of keys is in the Week 4 glossary; device-fleet terms come from the NMS mTLS worked answer in 03-questions.md.)

| Term | Meaning |
|---|---|
| **PKI** (Public Key Infrastructure) | the system that answers "does this public key really belong to who it claims?" - via a trusted CA's signature |
| **X.509** | the standard certificate format |
| **Certificate** | a signed document binding an **identity** (name) to a **public key** |
| **CA** (Certificate Authority) | the trusted party that signs certificates |
| **Root CA** | the self-signed trust anchor at the top of the chain (kept offline) |
| **Intermediate / Issuing CA** | a CA signed by the root that does the day-to-day signing |
| **Leaf / end-entity** | the server/device certificate at the bottom of the chain |
| **Chain of trust** | leaf -> intermediate -> root; a verifier walks it up to a trusted root |
| **Trust store** | the set of root CAs a client trusts (`/etc/ssl/certs`, the browser root program) |
| **Subject / Issuer** | who the cert is *for* / who *signed* it |
| **SAN** (Subject Alternative Name) | the hostnames/identities a cert is valid for (what the client checks) |
| **CN** (Common Name) | the legacy subject-name field; **ignored** for hostname matching now |
| **Serial number** | unique per issuer; used for revocation |
| **Validity (notBefore / notAfter)** | the cert's lifetime window |
| **basicConstraints** | `CA:TRUE/FALSE` - may this cert sign others? `pathlen` caps how many sub-CAs below it |
| **keyUsage** | allowed key operations (`keyCertSign`, `digitalSignature`, `keyEncipherment`) |
| **EKU** (Extended Key Usage) | the cert's purpose (`serverAuth`, `clientAuth`, `codeSigning`) |
| **CSR** (Certificate Signing Request) | public key + identity sent to a CA to be signed into a cert |
| **Self-signed** | issuer == subject (a root, or an untrusted standalone cert) |
| **Path building / verification** | constructing + checking the chain to a trusted root |
| **Revocation** | invalidating a cert before it expires |
| **CRL** (Certificate Revocation List) | a signed list of revoked serial numbers |
| **OCSP** (Online Certificate Status Protocol) | a live "is this serial revoked?" check; **OCSP stapling** = server attaches a fresh response |
| **CT** (Certificate Transparency) | public append-only logs of every issued cert (detects mis-issuance); **SCT** = proof of logging |
| **CAA** (Certification Authority Authorization) | a DNS record declaring *which* CAs may issue for a domain |
| **ACME** | the automated cert-issuance protocol (Let's Encrypt) |
| **mTLS** (mutual TLS) | both sides present + verify certs (`clientAuth` + `serverAuth`) |
| **TLS / NETCONF-over-TLS** | transport security; the NMS<->device management channel |
| **Call Home** (RFC 8071) | the device dials *out* to the NMS (works through NAT); device = TLS client |
| **ClientHello / ServerHello** | the first TLS handshake messages (the client speaks first) |
| **CertificateRequest / CertificateVerify** | the messages that *force* mutual auth / *prove* possession of the private key |
| **verify error codes** | openssl: **10** expired · **18** self-signed · **20** unable to get local issuer · **62** hostname mismatch · **79** invalid CA cert |
| **HSM** (Hardware Security Module) | tamper-resistant hardware that stores keys and signs without exposing them |
| **TPM** (Trusted Platform Module) | an on-device secure chip; keys generated inside never leave |
| **IDevID / LDevID** (IEEE 802.1AR) | a device's factory **birth cert** / its **operational cert** issued after onboarding |
| **EST** (Enrollment over Secure Transport, RFC 7030) | the TLS-based protocol that carries a CSR to the CA and returns the signed cert |
| **BRSKI** (Bootstrapping Remote Secure Key Infrastructure, RFC 8995) | zero-touch device onboarding using the IDevID |
| **RA** (Registration Authority) | approves *who* may enroll (vets the IDevID) before the CA signs |

# Reference

## 1. Setup (throwaway container)

```bash
bash start-lab.sh            # disposable Ubuntu, grouped under 'cyber-forge'
bash /lab/setup.sh           # openssl, xxd, nmap, ca-certificates
mkdir -p ~/pki               # each Part gets its own sub-folder: A-anatomy, B-chain, C-forge
```

## 2. Read a certificate

```bash
openssl x509 -in cert.crt -noout -text                               # whole decoded cert
openssl x509 -in cert.crt -noout -subject -issuer -dates             # quick triage
openssl x509 -in cert.crt -noout -ext subjectAltName,extendedKeyUsage,basicConstraints
openssl x509 -in cert.crt -checkend 2592000 && echo ">30d" || echo "RENEW (expires <30d)"
```

## 3. Build a 3-tier chain (root → intermediate → leaf)

```bash
# ROOT (self-signed, CA:TRUE)
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out root.key
openssl req -x509 -new -key root.key -sha256 -days 3650 -subj "/CN=Root CA" \
  -addext "basicConstraints=critical,CA:TRUE" -addext "keyUsage=critical,keyCertSign,cRLSign" -out root.crt
# INTERMEDIATE (CA:TRUE, pathlen:0) — root signs it
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out inter.key
openssl req -new -key inter.key -subj "/CN=Issuing CA" -out inter.csr
printf 'basicConstraints=critical,CA:TRUE,pathlen:0\nkeyUsage=critical,keyCertSign,cRLSign\n' > inter.ext
openssl x509 -req -in inter.csr -CA root.crt -CAkey root.key -CAcreateserial -sha256 -days 1825 -extfile inter.ext -out inter.crt
# LEAF (CA:FALSE, SAN, serverAuth) — intermediate signs it
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out server.key
openssl req -new -key server.key -subj "/CN=lab.local" -out server.csr
printf 'basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\nextendedKeyUsage=serverAuth\nsubjectAltName=DNS:lab.local,DNS:www.lab.local\n' > server.ext
openssl x509 -req -in server.csr -CA inter.crt -CAkey inter.key -CAcreateserial -sha256 -days 365 -extfile server.ext -out server.crt
```

## 4. Verify + serve the chain

```bash
openssl verify -CAfile root.crt -untrusted inter.crt server.crt         # -> server.crt: OK
# serve leaf + intermediate (MUST use -cert_chain, or the client gets error 20)
openssl s_server -accept 4443 -cert server.crt -key server.key -cert_chain inter.crt -www & SRV=$!
openssl s_client -connect 127.0.0.1:4443 -CAfile root.crt -verify_hostname lab.local -brief </dev/null
openssl s_client -connect 127.0.0.1:4443 -showcerts </dev/null 2>/dev/null | grep -c 'BEGIN CERTIFICATE'   # how many presented
pkill -f s_server
```

## 5. The five forge-tests (break → exact error)

| # | How to break it | Error |
|---|---|---|
| 10 | `openssl ca … -enddate <past>` then verify | `certificate has expired` |
| 62 | `openssl verify … -verify_hostname wrong.example server.crt` | `hostname mismatch` |
| 20 | verify against the WRONG `-CAfile`, OR omit `-untrusted inter.crt` | `unable to get local issuer certificate` |
| 18 | verify a self-signed leaf against itself | `self signed certificate` |
| 79 | sign a cert with a `CA:FALSE` leaf, then verify the result | `invalid CA certificate` |

## 6. Gotchas

| Symptom | Cause | Fix |
|---|---|---|
| client `unable to get local issuer certificate` but the cert is fine | server sent leaf only | start `s_server` with `-cert_chain inter.crt`; check with `-showcerts` |
| `openssl ca` fails: "no value ... new_certs_dir" | the `ca` config needs a `new_certs_dir` that exists | add `new_certs_dir = $dir/newcerts` and `mkdir -p` it |
| can't make an *expired* cert with `x509 -req` | `-not_before/-not_after` need OpenSSL 3.2+; Ubuntu 22.04 has 3.0.2 | use `openssl ca` with `-startdate/-enddate` (past dates) |
| browser ignores my CN hostname | CN-only certs are rejected | put the hostname in `subjectAltName` |
| same error 20 for two different problems | 20 = "couldn't build a path" (untrusted root OR missing intermediate) | look at what's *presented* (`-showcerts`) before concluding trust vs config |

## 7. Tie-in + where this goes

- **NETCONF-over-TLS:** NMS = client with a trust store; each device = server presenting leaf + issuing-CA; mutual TLS adds device-validates-NMS (`clientAuth`). A device presenting only its leaf = silent "unreachable" alarms.
- **Revocation** (CRL/OCSP) and **Certificate Transparency** are concept-level this week; CT-log monitoring + cert-feature anomaly detection is the Level-3 detection tie-in.
