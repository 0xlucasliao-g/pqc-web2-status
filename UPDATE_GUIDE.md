# Daily update guide (Web2 PQ Readiness Tracker)

Written for a fresh automated run with no memory of earlier runs. The dashboard (`index.html`) renders entirely from JSON, so a daily update is: probe, scan, edit JSON, validate, commit, push. No build step.

| File | Purpose |
| --- | --- |
| `data/pqc-web2.json` | Source of truth: layers, statuses/tiers, segments, algorithms, companies, rows (one per company × component), standards timeline, `meta.context` ("Why now") |
| `data/tls-probes.json` | Output of `tools/probe_tls.py` (live hybrid ML-KEM handshake test of each company's `probe_hosts`) |
| `data/changelog.json` | One entry per meaningful change: `{date, company, type, summary, url}` |
| `data/latest-update.json` | Copy for the "Latest Update" banner at the top of the site |
| `tools/validate.py` | Schema/reference checks; `--links` also GETs every URL |
| `tools/probe_tls.py` | TLS probe; needs the OpenSSL >= 3.5 CLI |

Repo: https://github.com/0xlucasliao-g/pqc-web2-status (push as `0xlucasliao-g`; gh CLI + git credential helper are already configured on the box). Live: https://0xlucasliao-g.github.io/pqc-web2-status/. Companion crypto tracker: https://0xlucasliao-g.github.io/pqc-status/.

## Daily routine (Asia/Singapore dates, YYYY-MM-DD)

1. `cd /workspace/pqc-web2-status && git pull --ff-only` (clone the repo there if the folder is missing).
2. **Probe:** `python3 tools/probe_tls.py`. Compare with the previous `data/tls-probes.json` (`git diff data/tls-probes.json`). A host flipping between Accepted/Refused is a changelog entry (`type: probe`) and may justify a row change (see rules: a probe alone can support at most *Partially deployed* for a public edge, never *Default on* for a whole product).
3. **Scan the sources below** for anything published since `meta.last_updated`. Prioritise: vendor blogs/release notes, NIST/NSA/CISA, IETF (RFC publications), CA/B Forum ballots, browser root programs.
4. **Edit rows** in `data/pqc-web2.json` that changed: `status`, `proposed`, `solution`, `pq_algorithms`, `notes`, `sources[]`; set that row's `last_checked` to today. Bump `last_checked` (rows and companies) you re-verified without change. Update the company `summary`, `roadmap`, `headline[]` if the headline story changed. Add rows for newly documented components (id = `company-layer`, suffix `-2`, `-3` if needed).
5. **Standards / context:** add new standards, statements or deadlines to `standards[]` (`kind`: published | statement | deadline | draft). Keep `meta.context` to the 4–6 most important recent events, newest first.
6. **Changelog:** add entries to `data/changelog.json`. `type` is one of `status-change`, `plan`, `implementation`, `statement`, `standard`, `probe`, `correction`, `initial`. `company` is a company id or `all`.
7. Set `meta.last_updated` to today.
8. If something substantive changed, rewrite `data/latest-update.json` (see **Latest Update banner** below). If nothing changed, leave the previous banner alone.
9. `python3 tools/validate.py` must print `OK`. Run `python3 tools/validate.py --links` too; replace any 404/410 links. 401/403/429/503 are usually bot protection: confirm with `curl -A "Mozilla/5.0" -L <url>`; keep the link if the page exists.
10. Commit and push: `git add -A && git commit -m "data: YYYY-MM-DD daily scan (<short list>)" && git push`. If nothing changed except probe timestamps and `last_checked`, still commit (it records that the scan ran).
11. Pages redeploys automatically from `main`; confirm `curl -sI https://0xlucasliao-g.github.io/pqc-web2-status/` returns 200.

## Latest Update banner

The site shows a "Latest Update" banner at the top, rendered from `data/latest-update.json`:

```json
{"date":"2026-12-07","label":"7 Dec 2026","markdown":"..."}
```

Rewrite this file **only when something substantive changed**, using today's Asia/Singapore date (`date` as YYYY-MM-DD, `label` like `7 Dec 2026`). If the daily scan found nothing new, leave the previous banner as-is (do not bump the date).

Write `markdown` in the same style as the daily summary:

- a short intro line (TLS probe result, last-checked, whether any status changed), then "Here's what was new:"
- one bold-labelled item per company or body (`**Microsoft (Windows, Edge):** …`, `**CERT-In (India):** …`)
- plain full sentences
- source links set inline on descriptive words (`[advisory CIAD-2026-0063](https://…)`), never bare URLs
- supported markup only: `**bold**`, `[text](https://url)` links, `` `inline code` ``, `- ` bullet lists, and paragraphs

`tools/validate.py` checks the date format and that every markdown link is `https`.

## Status rules (keep these strict)

| Status | Tier | Use when |
| --- | --- | --- |
| Complete | Shipped | Fully migrated for that component, no meaningful classical fallback. Rare. |
| Default on | Shipped | Shipped and enabled by default for users/customers (classical fallback for non-PQ peers is fine). |
| Partially deployed | Shipped | Default on for some products/paths only, or observed live on public endpoints (probe) without a company statement covering the component. |
| Available (opt-in) | Available | GA but customers/admins must enable or configure it (e.g. Windows Schannel hybrid TLS, AWS ALB PQ policies, KMS PQ key types). |
| Testing | Available | Preview, beta, experiment, private-PKI-only, test trust stores. |
| Proposed | Announced | Public plan with a named scheme and/or a dated target, not usable yet. |
| In research | Announced | Roadmap mention or research with no named scheme or date. |
| No solution | No plan | Shor-exposed and no public plan found. |
| Unknown | No plan | Evidence insufficient; **a note is required** saying what is missing. |
| Not required | Shipped | Grover-only exposure with adequate parameters (AES-256, SHA-256+). Never for Shor-broken rows. |

- Never fabricate versions, dates or percentages; copy them from the source. If a claim is only in a third-party article, say so in `notes`.
- Default-on vs opt-in vs announced is the core distinction of this tracker; when unsure, pick the less-ready status and explain in `notes`.
- Public WebPKI: no root store accepts PQ X.509 yet; PQ authentication arrives via Merkle Tree Certificates (Chrome CQRS, Let's Encrypt, Cloudflare). Do not mark public TLS certificates as shipped until MTCs are trusted by default in a browser.

## Where to look

**Standards & government:** NIST PQC (https://csrc.nist.gov/projects/post-quantum-cryptography; FIPS 206 FN-DSA and the HQC draft are pending; NIST promised a revised, more aggressive deprecation timeline on 3 Dec 2026, see https://www.nist.gov/pqc/nist-statement-implications-recent-research-cryptographic-security), NIST IR 8547 (https://csrc.nist.gov/pubs/ir/8547/final), NSA PQC hub (https://www.nsa.gov/Cybersecurity/Post-Quantum-Cryptography-Resource-Hub/), CISA, EO 14412 follow-ups, EU PQC roadmap (https://digital-strategy.ec.europa.eu/en/library/coordinated-implementation-roadmap-transition-post-quantum-cryptography), UK NCSC (https://www.ncsc.gov.uk/guidance/pqc-migration-timelines), IETF datatracker (TLS, LAMPS, PLANTS, IPSECME, SSHM) and https://www.rfc-editor.org/subjects/ml-kem/, CA/B Forum ballots (https://cabforum.org/), CIRG (https://cirg.org).

| Segment | Sources |
| --- | --- |
| Browsers | Chrome security blog (https://blog.google/security/), Chrome Root Program CQRP (https://googlechrome.github.io/chromerootprogram/cqrp/), Mozilla blog + Firefox release notes, Microsoft PQC tech blog (https://techcommunity.microsoft.com/category/microsoft-security/blog/post-quantum-crypto-tech-blog), Apple root program posts (mtcs list: https://groups.google.com/a/chromium.org/g/mtcs), Cloudflare PQC support list (https://developers.cloudflare.com/ssl/post-quantum-cryptography/pqc-support/) |
| Cloud | AWS PQ confidentiality table (https://aws.amazon.com/security/post-quantum-cryptography/aws-pq-readiness-confidentiality/), AWS Security Blog; Google Cloud blog + KMS release notes; Microsoft Security blog, Azure updates; Oracle Java/OpenJDK JEPs, OCI blog; IBM newsroom, Key Protect docs; Alibaba Cloud docs (ESA, KMS) |
| CDN | Cloudflare blog (https://blog.cloudflare.com/tag/post-quantum/), Akamai blog + techdocs, Fastly blog/docs |
| OS & devices | Apple Platform Security guide, Windows/Windows Server release notes, Android source/security bulletins, Samsung newsroom + semiconductor blog, OpenSSL/OpenSSH release notes, kernel.org |
| Messaging | signal.org/blog, security.apple.com, engineering.fb.com (WhatsApp), Zoom support/news |
| Identity & PKI | letsencrypt.org/blog, DigiCert/Sectigo docs, Okta security blog (https://sec.okta.com) |
| HSM | Thales data-protection updates, Entrust newsroom, Utimaco product pages, NIST CMVP/CAVP listings |
| Payments | Visa/Mastercard newsrooms and submissions, EMVCo, Stripe blog (watch the 31 Dec 2026 API/Dashboard commitment), Swift insights/release notes, PayPal developer/newsroom |
| Chips | Intel security pages, NXP and Infineon PQC pages and product notes |

Secondary trackers for spotting news (verify against primary sources before editing): https://pqc.tencent.com, https://www.postquantumsecurity.org, https://pkic.org/wg/pqc/pqccm/.

## Adding a company or layer

- **Company:** append to `companies[]` (`id, name, segment, summary, roadmap, headline[], probe_hosts[], last_checked`) and add at least one row. Keep the segment list in `segments[]`.
- **Layer ids are fixed** (`kex, certs, codesign, rest, hash, kms, vpn, e2ee, rot`); adding one needs a UI review.
- **Algorithm:** append to `algorithms[]` with `impact` = `shor` | `grover` | `pq` and a source; reference it by id in `vulnerable[]` (classical) or `pq_algorithms[]` (PQ).
