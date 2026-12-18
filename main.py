import os, sqlite3, uuid
from datetime import datetime, timezone
from functools import wraps
from flask import Flask, jsonify, request, abort

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("DATABASE_PATH", os.path.join(APP_DIR, "saad_drama.db"))
ADMIN_TOKEN = os.environ.get("ADMIN_TOKEN", "")
app = Flask(__name__)
app.config["JSON_AS_ASCII"] = False

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS items (
            id TEXT PRIMARY KEY, title TEXT NOT NULL, type TEXT NOT NULL,
            description TEXT DEFAULT '', image_url TEXT DEFAULT '',
            stream_url TEXT DEFAULT '', category TEXT DEFAULT '',
            is_published INTEGER DEFAULT 1, created_at TEXT NOT NULL
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS sports (
            id TEXT PRIMARY KEY, competition TEXT NOT NULL, home TEXT NOT NULL,
            away TEXT NOT NULL, home_score INTEGER, away_score INTEGER,
            status TEXT DEFAULT 'scheduled', starts_at TEXT DEFAULT '',
            updated_at TEXT NOT NULL
        )""")

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not ADMIN_TOKEN:
            return jsonify(error="ADMIN_TOKEN is not configured on the server"), 503
        supplied = request.headers.get("X-Admin-Token", "")
        if supplied != ADMIN_TOKEN:
            return jsonify(error="unauthorized"), 401
        return fn(*args, **kwargs)
    return wrapper

def valid_url(value, allow_empty=True):
    if not value and allow_empty:
        return True
    return isinstance(value, str) and (value.startswith("https://") or value.startswith("http://"))

@app.get("/")
def home():
    return jsonify(
        name="Saad Drama API",
        message="واجهة سعد دراما تعمل. راجع /health و /api/v1/catalog",
        docs="/api/v1/catalog"
    )

@app.get("/health")
def health():
    return jsonify(status="ok", service="saad-drama-api", time=datetime.now(timezone.utc).isoformat())

@app.get("/api/v1/catalog")
def catalog():
    with db() as c:
        rows = c.execute("SELECT * FROM items WHERE is_published=1 ORDER BY created_at DESC").fetchall()
    return jsonify(items=[dict(r) for r in rows])

@app.get("/api/v1/items/<item_id>")
def get_item(item_id):
    with db() as c:
        row = c.execute("SELECT * FROM items WHERE id=? AND is_published=1", (item_id,)).fetchone()
    if not row: abort(404)
    return jsonify(item=dict(row))

@app.get("/api/v1/sports")
def get_sports():
    with db() as c:
        rows = c.execute("SELECT * FROM sports ORDER BY starts_at ASC").fetchall()
    return jsonify(matches=[dict(r) for r in rows])

@app.post("/api/v1/admin/items")
@admin_required
def add_item():
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    typ = str(data.get("type", "")).strip()
    if not title or typ not in {"channel", "movie", "series", "sports"}:
        return jsonify(error="title is required; type must be channel/movie/series/sports"), 400
    image = str(data.get("image_url", "")).strip()
    stream = str(data.get("stream_url", "")).strip()
    if not valid_url(image) or not valid_url(stream):
        return jsonify(error="image_url and stream_url must be HTTP(S) URLs"), 400
    item_id = str(data.get("id") or uuid.uuid4().hex[:12])
    with db() as c:
        c.execute("""INSERT INTO items(id,title,type,description,image_url,stream_url,category,is_published,created_at)
        VALUES(?,?,?,?,?,?,?,?,?)""", (
            item_id, title, typ, str(data.get("description", "")), image, stream,
            str(data.get("category", "")), 1 if data.get("is_published", True) else 0,
            datetime.now(timezone.utc).isoformat()
        ))
    return jsonify(ok=True, id=item_id), 201

@app.put("/api/v1/admin/items/<item_id>")
@admin_required
def update_item(item_id):
    data = request.get_json(silent=True) or {}
    allowed = {"title", "type", "description", "image_url", "stream_url", "category", "is_published"}
    fields = {k: v for k, v in data.items() if k in allowed}
    if not fields: return jsonify(error="no editable fields supplied"), 400
    if "type" in fields and fields["type"] not in {"channel", "movie", "series", "sports"}:
        return jsonify(error="invalid type"), 400
    for key in ("image_url", "stream_url"):
        if key in fields and not valid_url(str(fields[key])):
            return jsonify(error=f"{key} must be HTTP(S)"), 400
    sql = ", ".join(f"{k}=?" for k in fields)
    with db() as c:
        cur = c.execute(f"UPDATE items SET {sql} WHERE id=?", (*fields.values(), item_id))
    if cur.rowcount == 0: abort(404)
    return jsonify(ok=True)

@app.delete("/api/v1/admin/items/<item_id>")
@admin_required
def delete_item(item_id):
    with db() as c:
        cur = c.execute("DELETE FROM items WHERE id=?", (item_id,))
    if cur.rowcount == 0: abort(404)
    return jsonify(ok=True)

@app.post("/api/v1/admin/sports")
@admin_required
def add_sport():
    d = request.get_json(silent=True) or {}
    required = ["competition", "home", "away"]
    if any(not str(d.get(k, "")).strip() for k in required):
        return jsonify(error="competition, home and away are required"), 400
    match_id = str(d.get("id") or uuid.uuid4().hex[:12])
    with db() as c:
        c.execute("""INSERT INTO sports(id,competition,home,away,home_score,away_score,status,starts_at,updated_at)
        VALUES(?,?,?,?,?,?,?,?,?)""", (
            match_id, d["competition"], d["home"], d["away"], d.get("home_score"),
            d.get("away_score"), d.get("status", "scheduled"), d.get("starts_at", ""),
            datetime.now(timezone.utc).isoformat()
        ))
    return jsonify(ok=True, id=match_id), 201

@app.put("/api/v1/admin/sports/<match_id>")
@admin_required
def update_sport(match_id):
    d = request.get_json(silent=True) or {}
    allowed = {"competition", "home", "away", "home_score", "away_score", "status", "starts_at"}
    fields = {k: v for k, v in d.items() if k in allowed}
    if not fields: return jsonify(error="no fields supplied"), 400
    fields["updated_at"] = datetime.now(timezone.utc).isoformat()
    sql = ", ".join(f"{k}=?" for k in fields)
    with db() as c:
        cur = c.execute(f"UPDATE sports SET {sql} WHERE id=?", (*fields.values(), match_id))
    if cur.rowcount == 0: abort(404)
    return jsonify(ok=True)

init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "10000")))
