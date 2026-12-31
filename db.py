import os, json, sqlite3
from datetime import datetime, timezone
URL = os.getenv("DATABASE_URL", "")

def run(sql, args=()):
    if URL:
        import psycopg2
        con = psycopg2.connect(URL); sql = sql.replace("?", "%s")
    else:
        con = sqlite3.connect("nova.db")
    try:
        with con:
            cur = con.cursor()
            cur.execute("CREATE TABLE IF NOT EXISTS draws(draw_date TEXT PRIMARY KEY, data TEXT, updated TEXT)")
            cur.execute("CREATE TABLE IF NOT EXISTS update_log(draw_date TEXT, at TEXT, data TEXT)")
            cur.execute(sql, args)
            return cur.fetchall() if cur.description else []
    finally:
        con.close()

def save(d):
    a = (d["draw_date"], json.dumps(d, ensure_ascii=False), datetime.now(timezone.utc).isoformat())
    run("INSERT INTO draws VALUES(?,?,?) ON CONFLICT(draw_date) DO UPDATE SET data=excluded.data, updated=excluded.updated", a)
    run("INSERT INTO update_log VALUES(?,?,?)", (a[0], a[2], a[1]))

def draws(published_only=True):
    out = [dict(json.loads(a), updated=b) for a, b in run("SELECT data,updated FROM draws ORDER BY draw_date DESC")]
    return [d for d in out if d["published"] or not published_only]
