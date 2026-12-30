# Week 5 · PKI, certificates and TLS — Lab

👉 **[Visual recap](visual-lesson.html)**: one story, the diagrams and quick patterns. Open it in a browser or with Live Preview.

> [!IMPORTANT]
> **Start clean, even if you jumped straight to this week.**
> **You need:** Docker. Port 4443 free. Week 4 is helpful but not required: the lab builds its own certificates.
> From the repo folder, list leftovers from any week, then remove them:
> ```bash
> bash tools/lab-reset.sh          # lists only
> bash tools/lab-reset.sh --yes    # removes what was listed
> ```

> Everything runs in a throwaway Ubuntu container you own. You'll build a **real 3-tier certificate chain**, serve it, then deliberately **break certificates five ways** and read the exact error each one produces — because in the field, that error message *is* the diagnosis. All with **OpenSSL**.

![Root → Intermediate → Leaf chain of trust, and how a verifier walks it](img/chain-of-trust.svg)

---

## Contents

- [How to read this lab (so nothing is run blindly)](#how-to-read-this-lab-so-nothing-is-run-blindly)
- [Set up the throwaway box (one time)](#set-up-the-throwaway-box-one-time)
- [Part A — Basic (Tue): the anatomy of a certificate (~15 min)](#part-a--basic-tue-the-anatomy-of-a-certificate-15-min)
- [Part B — Intermediate (Wed): build a real 3-tier chain (~30 min)](#part-b--intermediate-wed-build-a-real-3-tier-chain-30-min)
  - [B1. The root CA (self-signed, offline trust anchor)](#b1-the-root-ca-self-signed-offline-trust-anchor)
  - [B2. The intermediate (issuing) CA — signed by the root](#b2-the-intermediate-issuing-ca--signed-by-the-root)
  - [B3. The server leaf — signed by the intermediate](#b3-the-server-leaf--signed-by-the-intermediate)
  - [B4. Verify and serve the full chain](#b4-verify-and-serve-the-full-chain)
- [Part C — Advanced (Thu): forge-tests — break a cert five ways (~30 min)](#part-c--advanced-thu-forge-tests--break-a-cert-five-ways-30-min)
  - [C1. Expired certificate → `certificate has expired` (error 10)](#c1-expired-certificate--certificate-has-expired-error-10)
  - [C2. Hostname / SAN mismatch → `hostname mismatch` (error 62)](#c2-hostname--san-mismatch--hostname-mismatch-error-62)
  - [C3. Untrusted issuer → `unable to get local issuer certificate` (error 20)](#c3-untrusted-issuer--unable-to-get-local-issuer-certificate-error-20)
  - [C4. Missing intermediate → `unable to get local issuer certificate` (error 20)](#c4-missing-intermediate--unable-to-get-local-issuer-certificate-error-20)
  - [C5. A leaf used as a CA → `invalid CA certificate` (error 79)](#c5-a-leaf-used-as-a-ca--invalid-ca-certificate-error-79)
- [Part D — Detect & fix, like a defender (Fri): audit what a server presents (~20 min)](#part-d--detect--fix-like-a-defender-fri-audit-what-a-server-presents-20-min)
- [What "good" looks like this week](#what-good-looks-like-this-week)

---

## How to read this lab (so nothing is run blindly)

Every command block is followed by a small table: **Command · What it does · Reads → Writes**. Follow the *Reads → Writes* column down a section to see the chain — the file one command writes is the file the next one reads. The gnarly OpenSSL commands also get a **Flags decoded** table (what each parameter does), because that's where the real learning is.

**Each Part works in its own folder** (`~/pki/A-anatomy`, `B-chain`, `C-forge`) so files never collide and you can redo any Part from scratch.

---

## Set up the throwaway box (one time)

> **Fastest path** — from your WSL repo, run:
>
> ```bash
> cd ~/MyWorkSpace/AI_Projects/Cyber-Forge/level-1-foundations/week-05-pki-certificates-tls
> bash start-lab.sh
> ```
>
> It launches the disposable container — grouped under the **cyber-forge** project in Docker Desktop — with this folder mounted read-only at `/lab`, auto-removed on `exit`. Then inside: `bash /lab/setup.sh` and `mkdir -p ~/pki`.

Manual equivalent:

```bash
docker run -it --rm ubuntu:22.04 bash
apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq openssl xxd nmap ca-certificates >/dev/null
useradd -m -s /bin/bash alice
mkdir -p ~/pki
openssl version        # VERIFY: OpenSSL 3.x
```

---

## Part A — Basic (Tue): the anatomy of a certificate (~15 min)

```bash
mkdir -p ~/pki/A-anatomy && cd ~/pki/A-anatomy
```

![The X.509 fields inside a certificate](img/cert-anatomy.svg)

First, read a **real** certificate from your system trust store, then make a quick self-signed one and compare.

```bash
# pick any trusted root shipped with the OS and read it in human form
ls /etc/ssl/certs/ | head
openssl x509 -in /etc/ssl/certs/ca-certificates.crt -noout -subject -issuer -dates 2>/dev/null | head
# make a throwaway cert so you can see the same fields on something you created
openssl req -x509 -newkey rsa:2048 -nodes -keyout a.key -out a.crt -days 1 \
  -subj "/CN=demo.local" -addext "subjectAltName=DNS:demo.local"
openssl x509 -in a.crt -noout -text | head -40
```

| Command | What it does | Reads → Writes |
|---|---|---|
| `openssl x509 -in a.crt -noout -subject -issuer -dates` | print just the key identity/validity lines | `a.crt` → prints |
| `openssl x509 -in a.crt -noout -text` | dump the **whole** certificate in readable form (every field + extension) | `a.crt` → prints |
| `-addext "subjectAltName=DNS:demo.local"` | attach a **SAN** so modern TLS clients accept the hostname | → into `a.crt` |

> **You should see:** Subject, Issuer (same as Subject, because it's self-signed), a Validity window, a Public-Key block, and an **X509v3 extensions** section (Basic Constraints, Key Usage, Subject Alternative Name). Every trust decision later reads these fields. **CN vs SAN:** note the hostname lives in **SAN** now, not just CN — a cert with only a CN is rejected by browsers.

**Flags decoded — `openssl x509` (the certificate-reading tool):**

| Flag | What it does |
|---|---|
| `-in FILE` | read this certificate (PEM) |
| `-noout` | don't re-print the base64 cert body (you want the *decoded* view) |
| `-text` | decode and print every field and extension |
| `-subject -issuer -dates` | print only those lines (quick triage) |
| `-ext subjectAltName,extendedKeyUsage,basicConstraints` | print only the named extensions |
| `-checkend N` | exit non-zero if the cert expires within N seconds (expiry monitoring) |

---

## Part B — Intermediate (Wed): build a real 3-tier chain (~30 min)

```bash
mkdir -p ~/pki/B-chain && cd ~/pki/B-chain
```

Real PKI never signs servers with the root. You'll build **Root CA → Intermediate (Issuing) CA → Leaf**, exactly like a public CA. The diagram at the top of this file is what you're building.

### B1. The root CA (self-signed, offline trust anchor)

```bash
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out root.key
openssl req -x509 -new -key root.key -sha256 -days 3650 -subj "/CN=CyberForge Root CA" \
  -addext "basicConstraints=critical,CA:TRUE" \
  -addext "keyUsage=critical,keyCertSign,cRLSign" -out root.crt
openssl x509 -in root.crt -noout -subject -issuer -ext basicConstraints,keyUsage
```

| Command | What it does | Reads → Writes |
|---|---|---|
| `openssl genpkey … -out root.key` | generate the root's private key (guard this with your life) | → `root.key` |
| `openssl req -x509 -new -key root.key …` | create a **self-signed** root cert (issuer = subject) | `root.key` → `root.crt` |
| `-addext "basicConstraints=critical,CA:TRUE"` | mark it a **CA** (allowed to sign other certs); `critical` = clients must honour it | → into `root.crt` |
| `-addext "keyUsage=critical,keyCertSign,cRLSign"` | this key may **sign certs** and **sign CRLs**, nothing else | → into `root.crt` |

### B2. The intermediate (issuing) CA — signed by the root

```bash
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out inter.key
openssl req -new -key inter.key -subj "/CN=CyberForge Issuing CA" -out inter.csr
cat > inter.ext <<'EXT'
basicConstraints=critical,CA:TRUE,pathlen:0
keyUsage=critical,keyCertSign,cRLSign
EXT
openssl x509 -req -in inter.csr -CA root.crt -CAkey root.key -CAcreateserial \
  -sha256 -days 1825 -extfile inter.ext -out inter.crt
openssl verify -CAfile root.crt inter.crt      # -> inter.crt: OK
```

| Command | What it does | Reads → Writes |
|---|---|---|
| `openssl req -new -key inter.key …` | make a **CSR** (Certificate Signing Request) for the intermediate | `inter.key` → `inter.csr` |
| `inter.ext` (`CA:TRUE,pathlen:0`) | it IS a CA, but `pathlen:0` = it may sign **leaves only**, no further sub-CAs | → extension file |
| `openssl x509 -req -in inter.csr -CA root.crt -CAkey root.key …` | the **root signs** the intermediate's CSR into a cert | `inter.csr`,`root.crt`,`root.key` → `inter.crt` |
| `openssl verify -CAfile root.crt inter.crt` | confirm the root really signed it | → `OK` |

### B3. The server leaf — signed by the intermediate

```bash
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out server.key
openssl req -new -key server.key -subj "/CN=lab.local" -out server.csr
cat > server.ext <<'EXT'
basicConstraints=critical,CA:FALSE
keyUsage=critical,digitalSignature,keyEncipherment
extendedKeyUsage=serverAuth
subjectAltName=DNS:lab.local,DNS:www.lab.local
EXT
openssl x509 -req -in server.csr -CA inter.crt -CAkey inter.key -CAcreateserial \
  -sha256 -days 365 -extfile server.ext -out server.crt
openssl x509 -in server.crt -noout -subject -issuer -ext subjectAltName,extendedKeyUsage,basicConstraints
```

| Flag in `server.ext` | What it does |
|---|---|
| `basicConstraints=critical,CA:FALSE` | this is a **leaf** — it may **not** sign other certs (Part C proves what happens if it tries) |
| `keyUsage=…digitalSignature,keyEncipherment` | the uses a TLS server key needs |
| `extendedKeyUsage=serverAuth` | purpose = **TLS server** (a `clientAuth` cert would be for mutual-TLS clients) |
| `subjectAltName=DNS:lab.local,DNS:www.lab.local` | the hostnames this cert is valid for (what the client actually checks) |

### B4. Verify and serve the full chain

```bash
# verify the leaf: root is trusted, intermediate supplied as "untrusted" (to be chained)
openssl verify -CAfile root.crt -untrusted inter.crt server.crt      # -> server.crt: OK

# serve it. A server MUST present leaf + intermediate, via -cert_chain
openssl s_server -accept 4443 -cert server.crt -key server.key -cert_chain inter.crt -www & SRV=$!
openssl s_client -connect 127.0.0.1:4443 -CAfile root.crt -verify_hostname lab.local -brief </dev/null
```

| Command | What it does | Reads → Writes / Result |
|---|---|---|
| `openssl verify -CAfile root.crt -untrusted inter.crt server.crt` | build the path leaf→inter→root and check every link | → `server.crt: OK` |
| `-cert_chain inter.crt` on `s_server` | make the server **send the intermediate too**, so the client can build the path | serves 2 certs |
| `openssl s_client … -CAfile root.crt -verify_hostname lab.local` | act as the client: trust the root, check the hostname | → `Verification: OK` + `Verified peername: lab.local` |

Before moving on — **who holds what, and who actually *sends* a certificate?** In this lab (one-way / server-auth TLS) **only the server presents certificates; the client sends none.**

![Who holds what and who sends what in a one-way TLS handshake](img/tls-who-sends-what.svg)

| Side | Holds | Sends on the wire |
|---|---|---|
| **Server** (`s_server`) | `server.key` (private), `server.crt` (leaf), `inter.crt` | **`server.crt` + `inter.crt`** — **never** `server.key`, **never** `root.crt` |
| **Client** (`s_client`) | `root.crt` (trust anchor, via `-CAfile`) | **nothing** — just the ClientHello + its ephemeral key share |

- `-cert server.crt -key server.key` = the leaf the server presents + the key that proves it owns it (the **key stays home**).
- `-cert_chain inter.crt` = "also send the intermediate," so the client can build the path.
- `-CAfile root.crt` (client) = the root it **already trusts** — the server never sends the root.
- `-verify_hostname lab.local` = check the leaf's **SAN** contains `lab.local`.

The client only *presents* a certificate in **mutual TLS** (`clientAuth`) — your NMS↔device case — which this lab doesn't do.

> **You should see:** `Verification: OK` and `Verified peername: lab.local`. Now prove **why the intermediate matters** — restart the server *without* `-cert_chain`:
>
> ```bash
> kill $SRV 2>/dev/null; sleep 1
> openssl s_server -accept 4443 -cert server.crt -key server.key -www & SRV=$!   # leaf only!
> openssl s_client -connect 127.0.0.1:4443 -CAfile root.crt -brief </dev/null | grep -i verif
> openssl s_client -connect 127.0.0.1:4443 -showcerts </dev/null 2>/dev/null | grep -c 'BEGIN CERTIFICATE'   # -> 1
> ```
>
> Now it fails with **`unable to get local issuer certificate`** and `-showcerts` shows only **1** cert. This single misconfiguration — "forgot the intermediate" — is one of the most common real-world TLS outages. Stop the server: `pkill -f s_server`.

---

## Part C — Advanced (Thu): forge-tests — break a cert five ways (~30 min)

```bash
mkdir -p ~/pki/C-forge && cd ~/pki/C-forge
cp ~/pki/B-chain/{root.crt,root.key,inter.crt,inter.key,server.key,server.csr,server.crt} .
```

![The five ways a certificate fails validation, and the exact error each gives](img/forge-tests.svg)

Each test deliberately produces an invalid cert, then you read the **exact `openssl verify` error**. Learn these five and you can diagnose almost any TLS trust failure on sight.

### C1. Expired certificate → `certificate has expired` (error 10)

Minting an *already-expired* cert needs the full CA tool (`openssl ca`) so you can set a past date:

```bash
mkdir -p ca/newcerts && touch ca/index.txt && echo 1000 > ca/serial
cat > ca.cnf <<'CNF'
[ca]
default_ca = CA_default
[CA_default]
dir = ./ca
new_certs_dir = $dir/newcerts
database = $dir/index.txt
serial = $dir/serial
default_md = sha256
policy = pol
[pol]
commonName = supplied
[v3]
basicConstraints=critical,CA:FALSE
subjectAltName=DNS:lab.local
CNF
openssl ca -batch -config ca.cnf -cert inter.crt -keyfile inter.key \
  -startdate 20200101000000Z -enddate 20200201000000Z -extensions v3 \
  -in server.csr -out expired.crt
openssl verify -CAfile root.crt -untrusted inter.crt expired.crt
```

> **You should see:** `error 10 … certificate has expired`. (This is also how expiry monitoring works — `openssl x509 -in server.crt -checkend 0` exits 0 if valid, non-zero if expired.)

### C2. Hostname / SAN mismatch → `hostname mismatch` (error 62)

The cert is perfectly valid — it's just for `lab.local`, and you ask for the wrong name:

```bash
openssl verify -CAfile root.crt -untrusted inter.crt -verify_hostname wrong.example server.crt
openssl verify -CAfile root.crt -untrusted inter.crt -verify_hostname lab.local    server.crt
```

> **You should see:** the first fails `error 62 … hostname mismatch`; the second is `OK`. This is the check that stops an attacker reusing a *valid* cert for `evil.com` on a server pretending to be `lab.local`.

### C3. Untrusted issuer → `unable to get local issuer certificate` (error 20)

Verify the good server cert against the **wrong** root:

```bash
openssl req -x509 -new -newkey rsa:2048 -nodes -keyout other.key -subj "/CN=Rogue Root" -days 10 -out other.crt 2>/dev/null
openssl verify -CAfile other.crt -untrusted inter.crt server.crt
```

> **You should see:** `error 20 … unable to get local issuer certificate` — the chain doesn't lead to a trusted root. (A **self-signed** leaf gives the sibling error 18 "self signed certificate".)

### C4. Missing intermediate → `unable to get local issuer certificate` (error 20)

Same error 20, different cause — the path **can't be built** because you didn't supply the intermediate:

```bash
openssl verify -CAfile root.crt server.crt          # no -untrusted inter.crt
```

> **You should see:** `error 20` again — but here the fix is *configuration* (send the intermediate), not *trust*. Same message, two very different root causes: this is why Part D teaches you to check **what the server actually presents**.

### C5. A leaf used as a CA → `invalid CA certificate` (error 79)

`server.crt` has `CA:FALSE`. Try to use it to sign another cert anyway, then verify that forged cert:

```bash
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out evil.key 2>/dev/null
openssl req -new -key evil.key -subj "/CN=evil.local" -out evil.csr
openssl x509 -req -in evil.csr -CA server.crt -CAkey server.key -CAcreateserial -days 10 -out evil.crt
cat server.crt inter.crt > asca.pem
openssl verify -CAfile root.crt -untrusted asca.pem evil.crt
```

> **You should see:** `error 79 … invalid CA certificate`. The maths of the signature is fine — but `basicConstraints: CA:FALSE` means the verifier **refuses to treat the leaf as a signer**. This is the check that stops a stolen server key from being used to mint trusted certs for other sites.

| Forge test | Error # | Message | Real-world cause |
|---|---|---|---|
| C1 expired | 10 | certificate has expired | nobody renewed it |
| C2 hostname | 62 | hostname mismatch | wrong SAN / cert reused |
| C3 untrusted issuer | 20 / 18 | unable to get local issuer / self signed | not a real CA, or self-signed |
| C4 missing intermediate | 20 | unable to get local issuer | server didn't send the chain |
| C5 leaf-as-CA | 79 | invalid CA certificate | `CA:FALSE` cert used to sign |

---

## Part D — Detect & fix, like a defender (Fri): audit what a server presents (~20 min)

```bash
cd ~/pki/B-chain
```

A defender's job is to look at a **live endpoint** and judge its certificate hygiene — exactly what you'd do to an NMS-managed device's NETCONF-over-TLS port.

```bash
# restart the good server (full chain)
pkill -f s_server 2>/dev/null; sleep 1
openssl s_server -accept 4443 -cert server.crt -key server.key -cert_chain inter.crt -www & SRV=$!

# 1) how many certs does it present, and who are they?
openssl s_client -connect 127.0.0.1:4443 -showcerts </dev/null 2>/dev/null \
  | grep -E 'subject|issuer'
# 2) is the leaf close to expiry? (30-day warning)
openssl x509 -in server.crt -checkend 2592000 && echo "OK: >30 days left" || echo "WARN: expires within 30 days"
# 3) full client-side validation (trust + hostname)
openssl s_client -connect 127.0.0.1:4443 -CAfile root.crt -verify_hostname lab.local -brief </dev/null 2>&1 | grep -Ei 'Verif|Protocol'
```

| Command | What it checks | What "bad" looks like |
|---|---|---|
| `s_client -showcerts … \| grep subject/issuer` | the **chain the server actually sends** | only 1 cert = missing intermediate (error 20 for clients) |

> **Note:** the first command has **no `-CAfile`**, so `s_client` can't trust the root and prints `Verification error: unable to get local issuer certificate` — that's **expected**. You're only *inspecting* what the server presents here (count the certs, read subject/issuer). The third command, with `-CAfile root.crt -verify_hostname`, is the one that does real validation and reports `Verification: OK`.
| `openssl x509 -checkend 2592000` | expiry within 30 days | non-zero exit = renew now |
| `s_client -CAfile … -verify_hostname …` | full trust + hostname validation | any `verify error` line |

> **Write the finding** (the shape you'll reuse): *where* (host:port) → *what* (the defect, with the command that shows it) → *so what* (impact) → *fix + verify*. Example: "`device01:6513` (NETCONF-over-TLS) presents only its leaf certificate (`s_client -showcerts` shows 1 cert); NMS clients without the intermediate pre-loaded fail validation with `unable to get local issuer certificate`, silently dropping the device from management. Fix: configure the device to present leaf + issuing-CA chain; verify with `s_client -showcerts` returning 2 certificates and `Verification: OK`."

**Clean up:** `pkill -f s_server` stops the server; `exit` destroys the container.

---

## What "good" looks like this week

You can read any certificate's fields and say what it's for; you can build and verify a root→intermediate→leaf chain and explain why the intermediate exists; and — the real skill — you can look at a validation error (`10`, `20`, `62`, `79`) and name the cause and the fix on sight. That's certificate literacy a security architect uses every time TLS "just doesn't work."
