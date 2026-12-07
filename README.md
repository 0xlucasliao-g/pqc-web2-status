# Web2 Post-Quantum Readiness Tracker

Independent, vendor-neutral dashboard of post-quantum cryptography (PQC) research and deployment across major technology companies (browsers, cloud, CDN, OS & devices, messaging, identity & PKI, HSMs, payments and chips), mapped to the web2 cryptographic lifecycle: key exchange/TLS, signatures & PKI, code/firmware signing, data at rest, hashing, KMS/HSM, VPN/SSH/IPsec, messaging E2EE and hardware roots of trust.

**Live:** https://0xlucasliao-g.github.io/pqc-web2-status/ · Companion (blockchains): https://0xlucasliao-g.github.io/pqc-status/

Each component records the quantum-vulnerable primitive, what is proposed, what has actually shipped, a status that separates **shipped/default on**, **available/opt-in** and **announced**, notes, sources and a `last_checked` date. A standards/regulation timeline covers NIST, NSA CNSA 2.0, IETF, CA/B Forum, EU, UK and US deadlines, and a live TLS probe tests whether each company's public endpoints accept hybrid ML-KEM (X25519MLKEM768).

## Layout

- `index.html`, `assets/app.js`, `assets/styles.css`: static dashboard, no build step, no dependencies.
- `data/pqc-web2.json`: source of truth. `data/changelog.json`: change log. `data/tls-probes.json`: probe output. `data/latest-update.json`: Latest Update banner copy.
- `tools/validate.py`: schema checks (`--links` checks every URL). `tools/probe_tls.py`: TLS probe (OpenSSL >= 3.5).
- `UPDATE_GUIDE.md`: the daily update procedure.

Preview locally: `python3 -m http.server 8000` and open http://localhost:8000.

Not security advice. Statuses summarise public statements and documentation; check the linked primary sources.
