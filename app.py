import os, secrets, sqlite3
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, g, abort
from werkzeug.security import generate_password_hash, check_password_hash
from data import ROLES, QUIZ

app = Flask(__name__)
os.makedirs(app.instance_path, exist_ok=True)
DB = os.path.join(app.instance_path, "skillbridge.db")
KEY = os.path.join(app.instance_path, "secret.key")
if not os.path.exists(KEY):
    with open(KEY, "w") as f: f.write(secrets.token_hex(32))
with open(KEY) as f: app.secret_key = f.read()
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
STATUSES = ["Saved", "Applied", "Interview", "Offer", "Rejected"]
SCHEMA = """
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE COLLATE NOCASE NOT NULL, password TEXT NOT NULL,
 skills TEXT DEFAULT '', role TEXT DEFAULT 'Web Developer', headline TEXT DEFAULT '', bio TEXT DEFAULT '', work TEXT DEFAULT '', public INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS internships(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id), company TEXT NOT NULL, position TEXT NOT NULL, deadline TEXT, status TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS scores(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id), score INTEGER, total INTEGER, taken TEXT DEFAULT CURRENT_TIMESTAMP);
"""

def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close(_):
    if "db" in g: g.db.close()

def run(sql, *args):
    with db() as con: return con.execute(sql, args)

with sqlite3.connect(DB) as con: con.executescript(SCHEMA)

@app.before_request
def guard():
    g.user = run("SELECT * FROM users WHERE id=?", session.get("uid")).fetchone()
    if request.method == "POST" and request.form.get("csrf") != session.get("csrf"):
        abort(400)

@app.context_processor
def inject():
    session.setdefault("csrf", secrets.token_hex(16))
    return {"csrf": session["csrf"]}

def login_required(view):
    @wraps(view)
    def wrapped(*a, **k):
        if not g.user: return redirect(url_for("login"))
        return view(*a, **k)
    return wrapped

def skills():
    return {s.strip().lower() for s in g.user["skills"].split(",") if s.strip()}

def analysis():
    role = g.user["role"] if g.user["role"] in ROLES else next(iter(ROLES))
    have, steps = skills(), ROLES[role]
    return role, steps, have, round(100 * sum(s[0] in have for s in steps) / len(steps))

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name, pw = request.form["username"].strip(), request.form["password"]
        if not (3 <= len(name) <= 30 and name.isalnum()) or len(pw) < 8:
            flash("Use 3-30 letters or numbers for the username and 8+ characters for the password.")
        else:
            try:
                uid = run("INSERT INTO users(username,password) VALUES(?,?)", name, generate_password_hash(pw)).lastrowid
                session.clear(); session["uid"] = uid
                return redirect(url_for("dashboard"))
            except sqlite3.IntegrityError:
                flash("That username is taken. Try another.")
    return render_template("auth.html", signup=True)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u = run("SELECT * FROM users WHERE username=?", request.form["username"].strip()).fetchone()
        if u and check_password_hash(u["password"], request.form["password"]):
            session.clear(); session["uid"] = u["id"]
            return redirect(url_for("dashboard"))
        flash("Wrong username or password.")
    return render_template("auth.html", signup=False)

@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/")
@login_required
def dashboard():
    role, _, _, pct = analysis()
    apps = run("SELECT COUNT(*) FROM internships WHERE user_id=?", g.user["id"]).fetchone()[0]
    best = run("SELECT MAX(score) FROM scores WHERE user_id=?", g.user["id"]).fetchone()[0]
    return render_template("dashboard.html", role=role, pct=pct, apps=apps, best=best, total=len(QUIZ))

@app.route("/analyzer", methods=["GET", "POST"])
@login_required
def analyzer():
    if request.method == "POST":
        role = request.form["role"]
        if role not in ROLES: abort(400)
        run("UPDATE users SET skills=?, role=? WHERE id=?", request.form["skills"][:500], role, g.user["id"])
        return redirect(url_for("analyzer"))
    role, steps, have, pct = analysis()
    return render_template("analyzer.html", roles=ROLES, role=role, steps=steps, have=have, pct=pct)

@app.route("/projects")
@login_required
def projects():
    have = skills()
    items = [{"role": r, "skill": s, "title": p, "tip": t, "known": s in have} for r, v in ROLES.items() for s, t, p in v]
    return render_template("projects.html", items=items, roles=ROLES)

@app.route("/tracker", methods=["GET", "POST"])
@login_required
def tracker():
    if request.method == "POST":
        f, action, uid = request.form, request.form["action"], g.user["id"]
        if action == "add" and f["company"].strip() and f["position"].strip() and f["status"] in STATUSES:
            run("INSERT INTO internships(user_id,company,position,deadline,status) VALUES(?,?,?,?,?)", uid, f["company"].strip(), f["position"].strip(), f["deadline"], f["status"])
        elif action == "update" and f["status"] in STATUSES:
            run("UPDATE internships SET status=? WHERE id=? AND user_id=?", f["status"], f["id"], uid)
        elif action == "delete":
            run("DELETE FROM internships WHERE id=? AND user_id=?", f["id"], uid)
        return redirect(url_for("tracker"))
    rows = run("SELECT * FROM internships WHERE user_id=? ORDER BY deadline='', deadline", g.user["id"]).fetchall()
    return render_template("tracker.html", rows=rows, statuses=STATUSES)

@app.route("/quiz", methods=["GET", "POST"])
@login_required
def quiz():
    result = None
    if request.method == "POST":
        picks = [request.form.get(f"q{i}") for i in range(len(QUIZ))]
        result = [(q, o[a], p == str(a)) for p, (q, o, a) in zip(picks, QUIZ)]
        run("INSERT INTO scores(user_id,score,total) VALUES(?,?,?)", g.user["id"], sum(r[2] for r in result), len(QUIZ))
    return render_template("quiz.html", quiz=QUIZ, result=result)

@app.route("/portfolio", methods=["GET", "POST"])
@login_required
def portfolio():
    if request.method == "POST":
        f = request.form
        run("UPDATE users SET headline=?, bio=?, work=?, public=? WHERE id=?", f["headline"][:120], f["bio"][:1000], f["work"][:2000], int("public" in f), g.user["id"])
        flash("Portfolio saved.")
        return redirect(url_for("portfolio"))
    return render_template("portfolio.html", p=g.user, edit=True)

@app.route("/p/<username>")
def public_portfolio(username):
    p = run("SELECT * FROM users WHERE username=?", username).fetchone()
    if not p or not (p["public"] or (g.user and g.user["id"] == p["id"])): abort(404)
    return render_template("portfolio.html", p=p, edit=False)

if __name__ == "__main__":
    app.run(debug=False)
