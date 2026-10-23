# Week 5 · PKI, certificates and TLS — Practice

> One sitting, ~40 min. A from-memory drill in your container, plus **one optional** guided room. Do the drill; expand the model answers only after you've tried.

## Core drill — from memory, in the container (~30 min)

Spin up a fresh box (`bash start-lab.sh`, then `bash /lab/setup.sh`, then `mkdir -p ~/pki && cd ~/pki`) and do these **without looking at the lab file**:

1. **Read a cert.** Make any self-signed cert and print its Subject, Issuer, validity, and SAN. Say in one line why Issuer == Subject. _(hint: `openssl req -x509`, `openssl x509 -text`)_
2. **Build a chain.** Make a **root**, an **intermediate** it signs, and a **leaf** the intermediate signs — with the right `basicConstraints` on each. _(hint: `genpkey`, `req -new`, `x509 -req -extfile`)_
3. **Verify it.** Prove the leaf validates against the root with the intermediate supplied — then show it **fails** when you omit the intermediate, and name the error. _(hint: `openssl verify -CAfile … -untrusted …`)_
4. **Break it three ways.** From the same chain, produce: a **hostname-mismatch** failure, an **untrusted-issuer** failure, and a **leaf-used-as-CA** failure. Write the error number + message for each.
5. **Audit a live server.** Serve the chain, then from a client count how many certs it presents and run full validation (trust + hostname). Say what a count of **1** would mean.
6. **Write the one-paragraph finding** for a device whose NETCONF-over-TLS port presents only its leaf.

> **Done when:** you built and verified a 3-tier chain from memory and can name the error for each of the three break cases.

<details><summary>Show model answers</summary>

**1.**
```bash
openssl req -x509 -newkey rsa:2048 -nodes -keyout a.key -out a.crt -days 1 \
  -subj "/CN=demo.local" -addext "subjectAltName=DNS:demo.local"
openssl x509 -in a.crt -noout -subject -issuer -dates -ext subjectAltName
```
Issuer == Subject because it's **self-signed**: it vouches for itself (a root, or an untrusted standalone cert — nothing above it).

**2.**
```bash
# root
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out root.key
openssl req -x509 -new -key root.key -sha256 -days 3650 -subj "/CN=Root CA" \
  -addext "basicConstraints=critical,CA:TRUE" -addext "keyUsage=critical,keyCertSign,cRLSign" -out root.crt
# intermediate (CA:TRUE, pathlen:0)
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out inter.key
openssl req -new -key inter.key -subj "/CN=Issuing CA" -out inter.csr
printf 'basicConstraints=critical,CA:TRUE,pathlen:0\nkeyUsage=critical,keyCertSign,cRLSign\n' > inter.ext
openssl x509 -req -in inter.csr -CA root.crt -CAkey root.key -CAcreateserial -sha256 -days 1825 -extfile inter.ext -out inter.crt
# leaf (CA:FALSE, SAN, serverAuth)
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out server.key
openssl req -new -key server.key -subj "/CN=lab.local" -out server.csr
printf 'basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\nextendedKeyUsage=serverAuth\nsubjectAltName=DNS:lab.local\n' > server.ext
openssl x509 -req -in server.csr -CA inter.crt -CAkey inter.key -CAcreateserial -sha256 -days 365 -extfile server.ext -out server.crt
```

**3.**
```bash
openssl verify -CAfile root.crt -untrusted inter.crt server.crt   # server.crt: OK
openssl verify -CAfile root.crt server.crt                        # error 20: unable to get local issuer certificate
```
Omitting `-untrusted inter.crt` means the path **can't be built** → **error 20**.

**4.**
```bash
# hostname mismatch -> error 62
openssl verify -CAfile root.crt -untrusted inter.crt -verify_hostname wrong.example server.crt
# untrusted issuer -> error 20 (verify against a different root)
openssl req -x509 -new -newkey rsa:2048 -nodes -keyout other.key -subj "/CN=Rogue" -days 10 -out other.crt 2>/dev/null
openssl verify -CAfile other.crt -untrusted inter.crt server.crt
# leaf-used-as-CA -> error 79
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out evil.key 2>/dev/null
openssl req -new -key evil.key -subj "/CN=evil.local" -out evil.csr
openssl x509 -req -in evil.csr -CA server.crt -CAkey server.key -CAcreateserial -days 10 -out evil.crt
cat server.crt inter.crt > asca.pem
openssl verify -CAfile root.crt -untrusted asca.pem evil.crt
```
`62 hostname mismatch` · `20 unable to get local issuer certificate` · `79 invalid CA certificate`.

**5.**
```bash
openssl s_server -accept 4443 -cert server.crt -key server.key -cert_chain inter.crt -www & SRV=$!
openssl s_client -connect 127.0.0.1:4443 -showcerts </dev/null 2>/dev/null | grep -c 'BEGIN CERTIFICATE'   # 2
openssl s_client -connect 127.0.0.1:4443 -CAfile root.crt -verify_hostname lab.local -brief </dev/null 2>&1 | grep -i verif
pkill -f s_server
```
A count of **1** means the server is **not sending the intermediate** → clients without it pre-loaded fail with `unable to get local issuer certificate`.

**6. Model finding:**

> **Incomplete certificate chain (Severity: Medium).** `device01:6513` (NETCONF-over-TLS) presents **only its leaf certificate** (`openssl s_client -showcerts` returns 1 certificate). **Impact:** NMS clients that don't already hold the issuing-CA certificate fail validation with `unable to get local issuer certificate` and silently drop the device from management; intermittent "device unreachable" alarms result. **Fix:** configure the device to present **leaf + issuing-CA** chain. **Verify:** `s_client -showcerts` returns 2 certificates and `s_client -CAfile root.crt -verify_hostname <device-fqdn>` reports `Verification: OK`.

</details>

## Optional guided room (later, not required)

TryHackMe / HackTheBox have free rooms on TLS and certificate inspection; `badssl.com` is a sanctioned test site with deliberately broken certs — `openssl s_client -connect expired.badssl.com:443 -brief </dev/null`, `wrong.host.badssl.com`, `self-signed.badssl.com`, `untrusted-root.badssl.com` each reproduce one of this week's forge-tests against a real public endpoint.

**Rules of engagement:** inspect certificates only on your own servers, lab targets, or sanctioned test sites (`badssl.com`). Reading a public site's certificate is fine; never probe your employer's endpoints, your ISP, or hosts you don't own.
