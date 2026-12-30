# Week 5 · PKI, certificates and TLS — Questions

> Answer without looking first, then expand **Show … answers** under each level to check. Write your answer under each question first.

## 🟩 Basic (recall + understanding)

1. What two things does an X.509 certificate **bind** together, and who vouches for that binding?
2. Where does a modern TLS client look for the hostname — **CN** or **SAN** — and why does it matter?
3. In a root → intermediate → leaf chain, which certificate lives in the client's **trust store**?
4. Why must a TLS server present the **intermediate** certificate, not just its own leaf?
5. What does `basicConstraints: CA:FALSE` forbid a certificate from doing?

<details><summary>🟩 Show Basic answers</summary>

1. It binds an **identity** (the Subject, e.g. `CN=lab.local` / SAN) to a **public key**, and a **Certificate Authority (CA)** vouches for it by **signing** the cert with the CA's private key.
2. The **SAN (Subject Alternative Name)**. Browsers have ignored CN for hostname matching since ~2017, so a cert with only a CN and no SAN is rejected even if everything else is valid.
3. The **root CA** (self-signed). The client trusts it implicitly; the intermediate and leaf are validated *up to* it, not stored.
4. Because the client builds the trust path **leaf → intermediate → root**. If the server sends only the leaf, the client can't find the issuer and fails with **`unable to get local issuer certificate`**. The root is in the trust store, but the intermediate is not — the server must supply it.
5. It forbids the cert from **signing other certificates** — it's a leaf / end-entity, not a CA. A verifier refuses to treat it as an issuer (`invalid CA certificate`, error 79).

</details>

## 🟦 Mid (apply + analyse)

1. You verify a server cert and get `error 20: unable to get local issuer certificate`. Name **two different** root causes and how you'd tell them apart.
2. Why does real PKI use an **intermediate** CA instead of signing servers directly with the root? Give two concrete reasons.
3. A cert's signature verifies mathematically, it's in-date, and it chains to a trusted root — but the browser still shows an error. Give two things that could still be wrong.
4. What is `pathlen:0` on an intermediate, and what attack/mistake does it limit?

<details><summary>🟦 Show Mid answers</summary>

1. (a) **Missing intermediate** — the chain is fine but the verifier wasn't *given* the intermediate (fix: supply it / have the server send it; check with `s_client -showcerts`). (b) **Untrusted issuer** — the chain genuinely doesn't lead to a trusted root (fix: add the correct root, or it's a rogue/self-signed cert). Tell them apart by checking **what the server actually presents** and whether the real root is trusted: if supplying the intermediate makes it pass, it was (a); if not, it's (b).
2. (a) **Blast radius / key protection** — the root key can stay **offline** in a vault; only the intermediate (replaceable) does day-to-day signing, so a compromised issuing CA doesn't force replacing every trust store on earth. (b) **Operational flexibility** — you can run multiple intermediates (per product, region, purpose), revoke or rotate one without touching the root, and delegate issuance.
3. (a) **Hostname mismatch** — the cert is valid but not for the name you requested (SAN doesn't list it → error 62). (b) **Revocation** — the cert was revoked (CRL/OCSP) even though it's otherwise valid. (Also: wrong **EKU** — e.g. a `clientAuth`-only cert used for a server, or the cert isn't yet valid (`notBefore` in the future).)
4. `pathlen:0` means this CA may sign **leaf certificates only** — **no further sub-CAs** beneath it. It limits delegation: a compromised or careless intermediate can't mint *another* CA and expand the trust tree without bound.

</details>

## 🟪 Advanced (design + evaluate — architect level)

1. Design the certificate strategy for NetMind's managed-device fleet (NMS ↔ thousands of devices over NETCONF-over-TLS). Cover: who issues device certs, mutual TLS, identity (what's in the SAN), and rotation.
2. Public TLS certs are being capped at ever-shorter lifetimes (~398 days, heading to ~47). Why is "short-lived + automated" more secure than "long-lived + manual," and what does it *require* operationally?
3. Revocation (CRL/OCSP) is famously unreliable ("fail open"). Explain the failure mode and two modern approaches that reduce reliance on it.
4. An attacker obtains a **valid** certificate for a lookalike domain and a **mis-issued** cert for your real domain from a sloppy CA. Which PKI defenses catch each, and what signal would a detection system watch?

<details><summary>🟪 Show Advanced answers</summary>

1. Stand up an **internal 2-tier CA**: offline **root**, online **issuing CA**. Each device gets a **leaf** with `extendedKeyUsage=serverAuth` (and `clientAuth` if the device must also authenticate *to* the NMS), SAN carrying a **stable device identity** (device ID / FQDN, not a mutable IP). Use **mutual TLS**: the device validates the NMS's `clientAuth` cert and vice-versa, so neither trusts an impostor. **Rotation**: short-lived device certs issued/renewed automatically (an internal ACME-style or NETCONF-based enrolment), so a stolen device key expires fast; keep the root offline and rotate the issuing CA on a schedule. Devices must present **leaf + issuing CA** so the NMS can build the path.
2. A **long-lived** cert is a long-lived liability: if its key leaks, the attacker has it for years, and revocation is unreliable (see Q3). **Short-lived** certs shrink that window to days and make a leaked key self-limiting. The price is that manual renewal becomes impossible at that cadence — it **requires automation** (issuance, deployment, and reload without downtime). It also forces good inventory: you can't renew what you don't know you have.
3. Clients often **"fail open"** — if they can't reach the CRL/OCSP responder (network blip, the responder is down, or an attacker blocks it), they treat the cert as **valid** rather than break the user's connection. So revocation can be silently bypassed by denying the check. Modern reductions: (a) **short-lived certs** make revocation largely moot — a 7-day cert barely needs revoking; (b) **OCSP stapling** / **CRLite**-style pushed revocation sets remove the real-time dependence on the CA; (c) **Certificate Transparency** doesn't revoke but makes mis-issuance *detectable*.
4. The **lookalike domain** cert is technically valid — PKI won't stop it; you catch it by **monitoring Certificate Transparency logs** for newly-issued certs on names similar to yours (typosquats, homoglyphs) and by brand/phishing detection. The **mis-issued cert for your real domain** is caught by **CT log monitoring** too (you see a cert you didn't request) plus **CAA records** (which restrict *which* CAs may issue for your domain). A detection system watches CT log streams for your domains and lookalikes, flags unexpected issuers, and alerts on CAA violations — a natural anomaly-detection feature set, which is the Level-3 tie-in.

</details>

---

## Worked answer — Advanced Q1: NetMind fleet certificate strategy (architect deep-dive)

> The quick answer is in the collapsible above. This is the full picture — what you'd hand to someone actually implementing it.

### Bird's-eye view — where each subsystem lives

![mTLS PKI bird's-eye deployment — CA, NMS, and device fleet](img/mtls-topology.svg)

**How to read it, in one idea: the CA is a passport office, not a border guard.**

The passport office (the CA) issues passports (certificates) *ahead of time*. When a device shows its passport at the border (the NMS), the guard does **not** phone the passport office — it checks the passport's seal (the CA's signature) against the office's known stamp (the CA cert it already holds). The office isn't in the loop at crossing time.

That is the key implementer insight — **where the CA belongs in mTLS:**

- The CA sits in a **secure zone, OFF the data path.** It signs certs during enrollment, then steps out.
- During a live NETCONF-over-TLS session, device and NMS talk **directly**. Each validates the other's cert **offline**, using the CA cert it was handed earlier. **The CA is never contacted** mid-session (the one optional exception is an OCSP revocation lookup — and even that is the NMS calling out, not the CA reaching in).
- So the CA is **not** a server everything connects to. It is an **issuer you provision from, in advance.** This is *why* PKI scales to thousands of devices: the busy component (the CA) is touched rarely (enroll + renew), and the frequent path (device ↔ NMS) never needs it.

Reading the arrows:

- **Trust flows DOWN** (vertical): offline root signs the issuing CA; the issuing CA signs the NMS cert and every device cert. Set up once.
- **Traffic flows ACROSS** (arrow ②): device ↔ NMS, every session — the only hot path.
- Arrow ① (enroll) runs at first boot and each renewal; arrow ③ (revocation) is optional.

### Who holds what (the same picture, as a text graph)

```
                 OFFLINE ROOT CA  —  "NetMind Root CA"
                 (air-gapped, key in HSM/safe · signs ONLY intermediates)
                                   |  signs
                 ISSUING CA  —  "NetMind Device Issuing CA"
                 (online, key in HSM · does ALL day-to-day signing)
                     |                                     |
          signs the NMS server cert            signs each device's operational cert
                     |                           (device enrolls via EST, RFC 7030)
                     v                                     v
   +------------------------------+        +------------------------------+
   |   NMS      -   TLS SERVER     |        |   DEVICE    -   TLS CLIENT    |
   |   nms.netmind.internal        |        |   ONT / router   (SN-12345)   |
   +------------------------------+        +------------------------------+
   | nms.crt   EKU = serverAuth    |        | dev.crt  EKU = clientAuth     |
   | nms.key   (private, in HSM)   |        | dev.key  (private, in TPM -   |
   | Issuing-CA cert -> verify devs|        |           never leaves chip)  |
   | device INVENTORY DB           |        | NetMind CA cert -> verify NMS |
   +--------------+---------------+        +--------------+---------------+
                  |                                       |
                  |  <======== MUTUAL TLS (both present + both verify) ========>
                  |    device -> NMS :  "I am SN-12345"            (clientAuth)
                  |    NMS -> device :  "I am the real NetMind NMS" (serverAuth)
                  v                                       v
         NMS verifies device cert:               Device verifies NMS cert:
          - chains to Issuing CA  OK              - chains to NetMind root OK
          - SAN serial in inventory OK            - SAN = nms.netmind.internal OK
          - EKU clientAuth, not revoked OK        - EKU serverAuth, in-date OK

   Scaling win: NMS trusts the CA, not 10,000 pinned device certs.
                Device trusts the CA, not a pinned NMS cert.
```

### The four design decisions

**1. Who issues device certs.** Run an **internal private PKI**, not a public CA — public CAs only issue for public DNS names, charge per cert, and depend on external validation. Use an **offline root** (powered off, in an HSM/safe, 15–20 yr, signs only intermediates) and an **online issuing CA** (key in HSM, 3–5 yr, does all signing). Give devices **two certs (IEEE 802.1AR):** an **IDevID** — a factory *birth certificate* in the TPM, globally unique, never changes — and an **LDevID**, the operational cert NetMind's CA issues after onboarding. The device proves itself with the IDevID to *earn* the LDevID. Enroll via **EST (RFC 7030)** (or BRSKI for zero-touch). The **private key is generated on-device and never leaves the TPM** — the CA only ever sees the public key in the CSR.

**2. Mutual TLS.** Unlike a browser (one-way), a fleet authenticates **both** directions — a rogue NMS is as dangerous as a rogue device. NMS verifies the device (`EKU clientAuth`, chain to issuing CA, then maps the SAN to its inventory record = *authentication*); device verifies the NMS (`EKU serverAuth`, chain to the NetMind root it holds). Each side holds **one CA cert, not the other side's individual certs** — that is the scaling win. Keep **authentication (who you are, from the cert) separate from authorization (what you may do, from NMS policy keyed on that identity).**

**3. Identity — what goes in the SAN.** Put the device's **immutable unique ID** (serial / MAC / UUID) in the SAN — as a URI SAN (`urn:netmind:device:SN-12345`), an `otherName`, or a stable internal FQDN. **Never an IP or mutable attribute** — devices re-IP, move, and sit behind NAT. The NMS validates **SAN against inventory** (CN is deprecated for identity — SAN is what's checked). Everything mutable (IP, location, customer) lives in the NMS DB *keyed by* the cert identity, so it never forces a reissue. The NMS cert's SAN is its reachable endpoint (`nms.netmind.internal`).

**4. Rotation.** Must be **automatic and short-lived** — you cannot hand-rotate thousands of remote devices, and a lost management channel = a truck roll. The **IDevID never rotates** (TPM birth cert); the **LDevID rotates** (90 days–1 yr) via EST `/simplereenroll` at ~2/3 of its lifetime. Use **make-before-break**: issue and confirm the new cert *before* retiring the old, so a failed renewal never bricks the channel. Renewal **rides the current cert** (mTLS) — only first enrollment needs the IDevID. **Pre-distribute or cross-sign the next issuing CA** before it's needed (the Let's Encrypt cross-sign lesson at fleet scale). For revocation, lean on **short lifetimes** (a compromised device simply isn't renewed and ages out) plus an **NMS-side deny-list** on cert serial for instant lockout — faster than waiting for CRL/OCSP to propagate.

### The handshake over time — the call-home sequence

The bird's-eye view shows *where* things live; this shows *when* each message happens, start to finish, from a device powering on in the field. Your mental model was right — here it is made precise:

![NETCONF Call Home + mutual TLS sequence — device boot to NETCONF session](img/callhome-sequence.svg)

Three things the sequence makes exact, and where your understanding needed a small tightening:

- **The device dials out, but it's still the TLS *client*.** In **Call Home (RFC 8071)** the *device* opens the TCP socket to the NMS on **port 4335** (`netconf-ch-tls`) — that's what lets it work from behind customer NAT, where the NMS could never reach *in*. But opening the socket doesn't change the TLS roles: the device is still the **TLS client**, the NMS the **TLS server**. (Only the *who-connects-to-whom* is reversed, not the handshake.)
- **"Verification and authentication" happens twice — once each way.** The NMS proves itself to the device (device checks `nms.crt` → chains to the NetMind root, SAN, `serverAuth`, dates). The device proves itself to the NMS (NMS checks `dev.crt` → chains to the Issuing CA, `clientAuth`, SAN serial in inventory, not revoked). The thing that *forces* the second direction is the NMS sending **`CertificateRequest`** in its hello — without it, TLS would be one-way like a browser. And "proves itself" is literal: each side signs the handshake transcript with its private key (**`CertificateVerify`**), which is how it demonstrates it actually *holds* the key its cert names — a stolen public cert alone is useless.
- **The roles flip once the tunnel is up.** The mTLS handshake decides *transport* roles (client/server). The moment the encrypted channel exists, the **NETCONF layer** takes over with the *opposite* roles: the **NMS is the NETCONF client** (it drives — `<get-config>`, `<edit-config>`), and the **device is the NETCONF server** (it holds the datastore and answers). Both send `<hello>` + `<capabilities>` first, then it's steady-state management + `<notification>` telemetry over that one channel.

**Pre-provisioning — exactly as you said.** Before any of this, the NMS already holds `nms.key` + `nms.crt` + the Issuing-CA cert, and the device already holds `dev.key` (in its TPM) + `dev.crt` + the NetMind CA cert. Nothing is fetched from the CA during boot. The **one** exception is a device's *very first* boot: it has only its factory **IDevID**, so it call-homes, enrolls via **EST/BRSKI**, receives its operational **LDevID**, and *then* every later reboot runs the sequence above directly — the CA is never in the live path again.

### Abbreviations used in this answer

- **TPM — Trusted Platform Module.** A dedicated, tamper-resistant security chip on the device. It generates the device's private key *inside* the chip and signs with it on-chip, so the private key **never leaves the hardware** — even if the device's main OS is compromised, the key can't be copied out. (This is why every diagram says `dev.key` "never leaves the chip.")
- **EKU — Extended Key Usage.** An X.509 certificate extension that **restricts what a certificate may be used for**. `serverAuth` = may act as a TLS server; `clientAuth` = may act as a TLS client. It's what stops a device cert (clientAuth) from being repurposed as a server cert, and vice-versa — the verifier rejects the wrong role.
- **IDevID — Initial Device Identifier** (IEEE 802.1AR). The device's permanent **birth certificate**, burned in at the factory and stored in the TPM. Globally unique, never changes, signed by the **manufacturer's** CA. Used only to bootstrap trust at the very first boot.
- **LDevID — Locally significant Device Identifier** (IEEE 802.1AR). The **operational** certificate, issued by the **owner's** CA (NetMind's) after the device enrolls. Scoped to this deployment, short-lived, rotated automatically — this is the cert used day-to-day.
- **BRSKI — Bootstrapping Remote Secure Key Infrastructure** (RFC 8995). A **zero-touch onboarding** protocol: a brand-new device uses its IDevID to automatically and securely prove who it is and receive its first LDevID — no technician typing credentials in the field. (It rides on **EST — Enrollment over Secure Transport**, RFC 7030, the TLS-based protocol that actually carries the CSR to the CA and returns the signed certificate.)
