import re
from datetime import date
from urllib.parse import urlparse
OFFICIAL = "https://www.millipiyangoonline.com/milli-piyango/yilbasi-cekilis-sonuclari-bilet-sorgulama"

def need(ok, msg):
    if not ok: raise ValueError(msg)

def validate(d):
    """Return (clean draw, incomplete?)."""
    need(isinstance(d, dict), "JSON must be an object")
    date.fromisoformat(str(d.get("draw_date")))
    n = d.get("digits")
    need(type(n) is int and 6 <= n <= 8, "digits: 6-8")
    for k in ("published", "complete"): need(type(d.get(k)) is bool, k + ": true/false")
    u = urlparse(str(d.get("source_url")))
    need(u.scheme == "https" and u.hostname in ("millipiyangoonline.com", "www.millipiyangoonline.com"), "source_url must be official")
    prizes = d.get("prizes")
    need(isinstance(prizes, list) and prizes, "prizes required")
    for p in prizes:
        need(isinstance(p, dict) and isinstance(p.get("name"), dict) and all(p["name"].get(l) for l in ("tr","ar","en")), "name needs tr, ar, en")
        need(type(p.get("amount")) is int and p["amount"] > 0, "amount: positive integer (full ticket, TRY)")
        m = p.get("match")
        need(type(m) is int and 1 <= m <= n, "match: trailing digits, 1..digits")
        need(isinstance(p.get("numbers"), list) and all(isinstance(x, str) and re.fullmatch(r"[0-9]{%d}" % m, x) for x in p["numbers"]), "numbers: strings with 'match' digits")
        need(p.get("winners") is None or type(p["winners"]) is int, "winners: integer or null")
    prizes.sort(key=lambda p: -p["amount"])
    return d, not d["complete"] or any(not p["numbers"] for p in prizes)
