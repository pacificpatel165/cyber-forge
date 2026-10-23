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
