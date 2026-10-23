# Week 5 · PKI, certificates and TLS — Questions

> Answer without looking first, then expand **Show … answers** under each level to check. Write your answer under each question first.

## Basic (recall + understanding)

1. What two things does an X.509 certificate **bind** together, and who vouches for that binding?
2. Where does a modern TLS client look for the hostname — **CN** or **SAN** — and why does it matter?
3. In a root → intermediate → leaf chain, which certificate lives in the client's **trust store**?
4. Why must a TLS server present the **intermediate** certificate, not just its own leaf?
5. What does `basicConstraints: CA:FALSE` forbid a certificate from doing?

<details><summary>Show Basic answers</summary>

1. It binds an **identity** (the Subject, e.g. `CN=lab.local` / SAN) to a **public key**, and a **Certificate Authority (CA)** vouches for it by **signing** the cert with the CA's private key.
2. The **SAN (Subject Alternative Name)**. Browsers have ignored CN for hostname matching since ~2017, so a cert with only a CN and no SAN is rejected even if everything else is valid.
3. The **root CA** (self-signed). The client trusts it implicitly; the intermediate and leaf are validated *up to* it, not stored.
4. Because the client builds the trust path **leaf → intermediate → root**. If the server sends only the leaf, the client can't find the issuer and fails with **`unable to get local issuer certificate`**. The root is in the trust store, but the intermediate is not — the server must supply it.
5. It forbids the cert from **signing other certificates** — it's a leaf / end-entity, not a CA. A verifier refuses to treat it as an issuer (`invalid CA certificate`, error 79).

</details>

## Mid (apply + analyse)

1. You verify a server cert and get `error 20: unable to get local issuer certificate`. Name **two different** root causes and how you'd tell them apart.
2. Why does real PKI use an **intermediate** CA instead of signing servers directly with the root? Give two concrete reasons.
3. A cert's signature verifies mathematically, it's in-date, and it chains to a trusted root — but the browser still shows an error. Give two things that could still be wrong.
4. What is `pathlen:0` on an intermediate, and what attack/mistake does it limit?

<details><summary>Show Mid answers</summary>

1. (a) **Missing intermediate** — the chain is fine but the verifier wasn't *given* the intermediate (fix: supply it / have the server send it; check with `s_client -showcerts`). (b) **Untrusted issuer** — the chain genuinely doesn't lead to a trusted root (fix: add the correct root, or it's a rogue/self-signed cert). Tell them apart by checking **what the server actually presents** and whether the real root is trusted: if supplying the intermediate makes it pass, it was (a); if not, it's (b).
2. (a) **Blast radius / key protection** — the root key can stay **offline** in a vault; only the intermediate (replaceable) does day-to-day signing, so a compromised issuing CA doesn't force replacing every trust store on earth. (b) **Operational flexibility** — you can run multiple intermediates (per product, region, purpose), revoke or rotate one without touching the root, and delegate issuance.
3. (a) **Hostname mismatch** — the cert is valid but not for the name you requested (SAN doesn't list it → error 62). (b) **Revocation** — the cert was revoked (CRL/OCSP) even though it's otherwise valid. (Also: wrong **EKU** — e.g. a `clientAuth`-only cert used for a server, or the cert isn't yet valid (`notBefore` in the future).)
4. `pathlen:0` means this CA may sign **leaf certificates only** — **no further sub-CAs** beneath it. It limits delegation: a compromised or careless intermediate can't mint *another* CA and expand the trust tree without bound.

</details>

## Advanced (design + evaluate — architect level)

1. Design the certificate strategy for NetMind's managed-device fleet (NMS ↔ thousands of devices over NETCONF-over-TLS). Cover: who issues device certs, mutual TLS, identity (what's in the SAN), and rotation.
2. Public TLS certs are being capped at ever-shorter lifetimes (~398 days, heading to ~47). Why is "short-lived + automated" more secure than "long-lived + manual," and what does it *require* operationally?
3. Revocation (CRL/OCSP) is famously unreliable ("fail open"). Explain the failure mode and two modern approaches that reduce reliance on it.
4. An attacker obtains a **valid** certificate for a lookalike domain and a **mis-issued** cert for your real domain from a sloppy CA. Which PKI defenses catch each, and what signal would a detection system watch?

<details><summary>Show Advanced answers</summary>

1. Stand up an **internal 2-tier CA**: offline **root**, online **issuing CA**. Each device gets a **leaf** with `extendedKeyUsage=serverAuth` (and `clientAuth` if the device must also authenticate *to* the NMS), SAN carrying a **stable device identity** (device ID / FQDN, not a mutable IP). Use **mutual TLS**: the device validates the NMS's `clientAuth` cert and vice-versa, so neither trusts an impostor. **Rotation**: short-lived device certs issued/renewed automatically (an internal ACME-style or NETCONF-based enrolment), so a stolen device key expires fast; keep the root offline and rotate the issuing CA on a schedule. Devices must present **leaf + issuing CA** so the NMS can build the path.
2. A **long-lived** cert is a long-lived liability: if its key leaks, the attacker has it for years, and revocation is unreliable (see Q3). **Short-lived** certs shrink that window to days and make a leaked key self-limiting. The price is that manual renewal becomes impossible at that cadence — it **requires automation** (issuance, deployment, and reload without downtime). It also forces good inventory: you can't renew what you don't know you have.
3. Clients often **"fail open"** — if they can't reach the CRL/OCSP responder (network blip, the responder is down, or an attacker blocks it), they treat the cert as **valid** rather than break the user's connection. So revocation can be silently bypassed by denying the check. Modern reductions: (a) **short-lived certs** make revocation largely moot — a 7-day cert barely needs revoking; (b) **OCSP stapling** / **CRLite**-style pushed revocation sets remove the real-time dependence on the CA; (c) **Certificate Transparency** doesn't revoke but makes mis-issuance *detectable*.
4. The **lookalike domain** cert is technically valid — PKI won't stop it; you catch it by **monitoring Certificate Transparency logs** for newly-issued certs on names similar to yours (typosquats, homoglyphs) and by brand/phishing detection. The **mis-issued cert for your real domain** is caught by **CT log monitoring** too (you see a cert you didn't request) plus **CAA records** (which restrict *which* CAs may issue for your domain). A detection system watches CT log streams for your domains and lookalikes, flags unexpected issuers, and alerts on CAA violations — a natural anomaly-detection feature set, which is the Level-3 tie-in.

</details>
