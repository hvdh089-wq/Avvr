import os, re, json, hmac, time, secrets
from flask import Flask, render_template, request, jsonify, session, redirect, abort, send_file
import db
from validation import validate, OFFICIAL
from lottery_service import check, SHARE

app = Flask(__name__, template_folder=".", static_folder=None)
app.config.update(SECRET_KEY=os.getenv("SECRET_KEY") or secrets.token_hex(32), MAX_CONTENT_LENGTH=512*1024,
    SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Strict", SESSION_COOKIE_SECURE=bool(os.getenv("RENDER")),
    PERMANENT_SESSION_LIFETIME=3600)
fails = []  # global login limit, per worker

def page(name, code=200):
    return render_template("page.html", page=name, draws=db.draws(), official=OFFICIAL), code

@app.get("/")
def home(): return page("home")
@app.get("/results")
def results(): return page("results")
@app.get("/history")
def history(): return page("history")
@app.get("/privacy")
def privacy(): return page("privacy")
@app.get("/static/css/style.css")
def css(): return send_file("style.css")
@app.get("/static/js/app.js")
def js(): return send_file("app.js")
@app.get("/api/draws")
def api_draws(): return jsonify(db.draws())
@app.get("/health")
def health(): return jsonify(status="ok")

@app.post("/api/check")
def api_check():
    j = request.get_json(silent=True)
    j = j if isinstance(j, dict) else {}
    num, kind, day = str(j.get("number", "")), str(j.get("type", "")), str(j.get("date", ""))
    if not re.fullmatch(r"[0-9]{6,8}", num) or kind not in SHARE: return jsonify(status="invalid"), 400
    return jsonify(check(next((d for d in db.draws() if d["draw_date"] == day), None), num, kind))

@app.route("/admin", methods=["GET", "POST"])
def admin():
    msg, warn, body = "", False, ""
    session.setdefault("csrf", secrets.token_hex(16))
    if request.method == "POST":
        if not hmac.compare_digest(request.form.get("csrf", "").encode(), session["csrf"].encode()): abort(400)
        if not session.get("admin"):
            fails[:] = [t for t in fails if time.time() - t < 900]
            pw = os.getenv("ADMIN_PASSWORD", "")
            if len(fails) >= 5: msg = "محاولات كثيرة، انتظر 15 دقيقة"
            elif pw and hmac.compare_digest(request.form.get("password", "").encode(), pw.encode()):
                session.clear(); session.permanent = True; session["admin"] = True
                return redirect("/admin")
            else: fails.append(time.time()); msg = "كلمة المرور غير صحيحة"
        elif "logout" in request.form:
            session.clear(); return redirect("/admin")
        else:
            try:
                f = request.files.get("file")
                if f and f.filename:
                    if not f.filename.lower().endswith(".json"): raise ValueError("JSON فقط")
                    body = f.read().decode("utf-8-sig")
                else: body = request.form.get("data", "")
                d, incomplete = validate(json.loads(body))
                if incomplete and d["published"] and "confirm" not in request.form:
                    warn, msg = True, "تحذير: البيانات غير مكتملة. فعّل خانة التأكيد ثم احفظ."
                else: db.save(d); msg = "تم الحفظ"
            except (ValueError, TypeError, RecursionError) as e: msg = f"خطأ: {e}"
    items = db.draws(False) if session.get("admin") else []
    if not body and items:
        body = json.dumps({k: v for k, v in items[0].items() if k != "updated"}, ensure_ascii=False, indent=2)
    return render_template("admin.html", msg=msg, warn=warn, body=body, items=items)

@app.errorhandler(404)
def nf(e): return page("404", 404)
@app.errorhandler(500)
def err(e): return "Server error. Please try again later.", 500

@app.after_request
def headers(r):
    r.headers.update({"X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY", "Referrer-Policy": "same-origin", "Permissions-Policy": "camera=(self)"})
    return r

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)))  # gunicorn also reads PORT
