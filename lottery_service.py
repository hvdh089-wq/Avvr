SHARE = {"tam": 1, "yarim": 0.5, "ceyrek": 0.25}

def check(draw, number, kind):
    if not draw: return {"status": "unavailable"}
    if len(number) != draw["digits"]: return {"status": "invalid", "digits": draw["digits"]}
    wins = [dict(p, share=p["amount"] * SHARE[kind]) for p in draw["prizes"] if number[-p["match"]:] in p["numbers"]]
    full = draw["complete"] and all(p["numbers"] for p in draw["prizes"])
    status = "win" if wins else "lose" if full else "unavailable"
    return {"status": status, "wins": wins, "number": number, "source": draw["source_url"]}
