#!/usr/bin/env python3
"""Validate data/pqc-web2.json, data/changelog.json, data/tls-probes.json and data/latest-update.json (no dependencies).
Usage: python3 tools/validate.py            # structure + reference checks
       python3 tools/validate.py --links    # also GET every URL (403/429 usually = bot protection)
"""
import json, re, sys, datetime, urllib.request, concurrent.futures as cf
ROOT = __file__.rsplit("/tools/", 1)[0]
errors, warns = [], []
def err(m): errors.append(m)
def warn(m): warns.append(m)
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
def is_date(s):
    if not isinstance(s, str) or not DATE.match(s): return False
    try: datetime.date.fromisoformat(s); return True
    except ValueError: return False
def is_url(u): return isinstance(u, str) and re.match(r"^https?://", u)

d = json.load(open(f"{ROOT}/data/pqc-web2.json"))
cl = json.load(open(f"{ROOT}/data/changelog.json"))
try: probes = json.load(open(f"{ROOT}/data/tls-probes.json"))
except FileNotFoundError: probes = None; warn("data/tls-probes.json missing (run tools/probe_tls.py)")

for k in ["meta", "layers", "statuses", "tiers", "vulnerabilities", "segments", "algorithms", "companies", "rows", "standards"]:
    if k not in d: err(f"missing top-level key: {k}")
if not is_date(d["meta"].get("last_updated")): err("meta.last_updated must be YYYY-MM-DD")
layers = {x["id"] for x in d["layers"]}
tiers = {x["id"] for x in d["tiers"]}
statuses = {x["id"]: x["tier"] for x in d["statuses"]}
for s, t in statuses.items():
    if t not in tiers: err(f"status {s}: unknown tier {t}")
vulns = {x["id"] for x in d["vulnerabilities"]}
segs = {x["id"] for x in d["segments"]}
algos = {a["id"]: a for a in d["algorithms"]}
comps = {c["id"]: c for c in d["companies"]}
if len(algos) != len(d["algorithms"]): err("duplicate algorithm id")
if len(comps) != len(d["companies"]): err("duplicate company id")
for a in d["algorithms"]:
    if a.get("impact") not in ("shor", "grover", "pq"): err(f"algorithm {a['id']}: bad impact")
    if not a.get("sources"): err(f"algorithm {a['id']}: no sources")
for c in d["companies"]:
    for f in ["id", "name", "segment", "summary", "last_checked"]:
        if not c.get(f): err(f"company {c.get('id')}: missing {f}")
    if c.get("segment") not in segs: err(f"company {c['id']}: unknown segment {c.get('segment')}")
    if not is_date(c.get("last_checked")): err(f"company {c['id']}: bad last_checked")
    for h in c.get("headline", []):
        if h.get("url") is not None and not is_url(h["url"]): err(f"company {c['id']}: bad headline url")
    if not any(r["company"] == c["id"] for r in d["rows"]): err(f"company {c['id']}: no rows")
ids = set()
for i, r in enumerate(d["rows"]):
    tag = r.get("id", f"row#{i}")
    if tag in ids: err(f"{tag}: duplicate row id")
    ids.add(tag)
    if r.get("company") not in comps: err(f"{tag}: unknown company {r.get('company')}")
    if r.get("layer") not in layers: err(f"{tag}: unknown layer {r.get('layer')}")
    if r.get("status") not in statuses: err(f"{tag}: unknown status {r.get('status')}")
    if r.get("vulnerability") not in vulns: err(f"{tag}: unknown vulnerability {r.get('vulnerability')}")
    for f in ["component", "proposed", "solution"]:
        if not isinstance(r.get(f), str) or not r.get(f): err(f"{tag}: missing {f} (use '-' when none)")
    for a in r.get("vulnerable", []):
        if a not in algos: err(f"{tag}: unknown algorithm {a}")
        elif algos[a]["impact"] == "pq": err(f"{tag}: '{a}' is PQ, not a vulnerable primitive")
    for a in r.get("pq_algorithms", []):
        if a not in algos: err(f"{tag}: unknown algorithm {a}")
        elif algos[a]["impact"] != "pq": err(f"{tag}: '{a}' listed as PQ but is classical")
    if not r.get("sources"): err(f"{tag}: no sources")
    for u in r.get("sources", []):
        if not is_url(u): err(f"{tag}: bad source url {u}")
    if not is_date(r.get("last_checked")): err(f"{tag}: bad last_checked")
    st, tier = r.get("status"), statuses.get(r.get("status"))
    if r.get("vulnerability") == "shor" and st == "Not required": err(f"{tag}: Shor-broken row cannot be 'Not required'")
    if tier in ("shipped", "available") and st != "Not required" and r.get("solution") in ("-", "", None): err(f"{tag}: {st} needs 'solution' text describing what shipped")
    if st in ("Default on", "Partially deployed", "Available (opt-in)", "Testing") and not r.get("pq_algorithms"): warn(f"{tag}: {st} without pq_algorithms")
    if st == "Unknown" and not r.get("notes"): err(f"{tag}: Unknown needs a note explaining what is missing")
for s in d["standards"]:
    if not is_date(s.get("date")): err(f"standard {s.get('title')}: bad date")
    if s.get("kind") not in ("published", "statement", "deadline", "draft"): err(f"standard {s.get('title')}: bad kind")
    if not is_url(s.get("url")): err(f"standard {s.get('title')}: bad url")
for e in cl.get("entries", []):
    if not is_date(e.get("date")): err(f"changelog: bad date {e.get('date')}")
    if e.get("company") != "all" and e.get("company") not in comps: err(f"changelog: unknown company {e.get('company')}")
    if e.get("url") is not None and not is_url(e["url"]): err(f"changelog: bad url {e.get('url')}")
if probes:
    for p in probes.get("results", []):
        if p.get("company") not in comps: err(f"probe: unknown company {p.get('company')}")

try:
    latest = json.load(open(f"{ROOT}/data/latest-update.json"))
except FileNotFoundError:
    latest = None
    err("missing data/latest-update.json")
except json.JSONDecodeError as e:
    latest = None
    err(f"latest-update.json: invalid JSON ({e})")
if latest is not None:
    if not is_date(latest.get("date")): err("latest-update: date must be YYYY-MM-DD")
    if not isinstance(latest.get("label"), str) or not latest.get("label").strip():
        err("latest-update: label required")
    if not isinstance(latest.get("markdown"), str) or not latest.get("markdown").strip():
        err("latest-update: markdown required")
    else:
        for m in re.finditer(r"\[([^\]]+)\]\(([^)]+)\)", latest["markdown"]):
            url = m.group(2)
            if not (isinstance(url, str) and re.match(r"^https://", url)):
                err(f"latest-update: link must be https: {url}")

if "--links" in sys.argv:
    urls = sorted(set(re.findall(r'https?://[^"\s]+', json.dumps(d) + json.dumps(cl) + json.dumps(latest or {}))))
    def check(u):
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) pqc-web2-linkcheck", "Accept": "text/html,application/pdf,*/*"})
            return u, urllib.request.urlopen(req, timeout=25).status
        except Exception as ex:
            return u, getattr(ex, "code", str(ex)[:80])
    with cf.ThreadPoolExecutor(12) as ex:
        for u, code in ex.map(check, urls):
            if code != 200: warn(f"link {code}: {u}" + (" (bot protection likely; verify manually)" if code in (401, 403, 429, 503) else ""))
    print(f"checked {len(urls)} urls")

for w in warns: print("WARN ", w)
for e in errors: print("ERROR", e)
print(f"{len(d['companies'])} companies, {len(d['rows'])} rows, {len(d['standards'])} standards, {len(cl.get('entries', []))} changelog entries, {len(probes['results']) if probes else 0} probes, latest-update {latest.get('date') if latest else 'missing'}")
print("OK" if not errors else f"{len(errors)} error(s)")
sys.exit(1 if errors else 0)
