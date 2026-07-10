"""
XY CYBER Intentionally Vulnerable Flask Lab

WARNING:
This application is intentionally insecure.
Use only in a local/private training lab.
Do not deploy to the public internet or production.
"""

import sqlite3
from pathlib import Path
from flask import Flask, request, redirect, render_template_string, g

APP_DIR = Path(__file__).parent
DB_PATH = APP_DIR / "lab.db"

app = Flask(__name__)
app.config["SECRET_KEY"] = "dev-only-not-a-real-secret"
app.config["DEBUG"] = True


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(DB_PATH)
    cur = db.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            message TEXT NOT NULL
        )
    """)

    cur.execute("DELETE FROM users")
    cur.execute("DELETE FROM comments")

    cur.executemany(
        "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
        [
            ("admin", "admin123", "admin"),
            ("student", "student123", "user"),
            ("analyst", "analyst123", "user"),
        ],
    )

    cur.executemany(
        "INSERT INTO comments (name, message) VALUES (?, ?)",
        [
            ("Alice", "Welcome to the vulnerable lab."),
            ("Bob", "Try scanning this app with Semgrep, Bandit, CodeQL, or ZAP."),
        ],
    )

    db.commit()
    db.close()


@app.route("/")
def home():
    return """
    <h1>XY CYBER Vulnerable Flask Lab</h1>
    <p>This app intentionally contains SQL Injection and XSS for scanner testing.</p>
    <ul>
        <li><a href="/login">SQL Injection lab: /login</a></li>
        <li><a href="/search?q=test">Reflected XSS lab: /search?q=test</a></li>
        <li><a href="/comments">Stored XSS lab: /comments</a></li>
    </ul>
    <p><strong>Warning:</strong> local/private lab only.</p>
    """


@app.route("/login", methods=["GET", "POST"])
def login():
    result = ""

    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        # INTENTIONAL VULNERABILITY: SQL Injection
        # Scanner target: user input is directly concatenated into a SQL query.
        query = (
            "SELECT id, username, role FROM users "
            f"WHERE username = '{username}' AND password = '{password}'"
        )

        db = get_db()
        user = db.execute(query).fetchone()

        if user:
            result = f"Logged in as {user['username']} with role {user['role']}"
        else:
            result = "Invalid credentials"

    return render_template_string(
        """
        <h2>Login</h2>
        <p><strong>Intentional issue:</strong> SQL Injection in the login query.</p>

        <form method="POST">
            <label>Username</label><br>
            <input name="username"><br><br>

            <label>Password</label><br>
            <input name="password" type="password"><br><br>

            <button type="submit">Login</button>
        </form>

        <p>{{ result }}</p>
        <p><a href="/">Back</a></p>
        """,
        result=result,
    )


@app.route("/search")
def search():
    q = request.args.get("q", "")

    # INTENTIONAL VULNERABILITY: Reflected XSS
    # Scanner target: user input is placed directly into HTML without escaping.
    html = f"""
    <h2>Search</h2>
    <p><strong>Intentional issue:</strong> Reflected XSS.</p>
    <form>
        <input name="q" value="{q}">
        <button type="submit">Search</button>
    </form>
    <p>You searched for: {q}</p>
    <p><a href="/">Back</a></p>
    """

    return render_template_string(html)


@app.route("/comments", methods=["GET", "POST"])
def comments():
    db = get_db()

    if request.method == "POST":
        name = request.form.get("name", "")
        message = request.form.get("message", "")

        # Stored values are inserted safely, but rendered unsafely below.
        db.execute(
            "INSERT INTO comments (name, message) VALUES (?, ?)",
            (name, message),
        )
        db.commit()
        return redirect("/comments")

    rows = db.execute("SELECT name, message FROM comments ORDER BY id DESC").fetchall()

    # INTENTIONAL VULNERABILITY: Stored XSS
    # Scanner target: stored user-controlled content is rendered with |safe.
    return render_template_string(
        """
        <h2>Comments</h2>
        <p><strong>Intentional issue:</strong> Stored XSS through unsafe rendering.</p>

        <form method="POST">
            <label>Name</label><br>
            <input name="name"><br><br>

            <label>Message</label><br>
            <textarea name="message"></textarea><br><br>

            <button type="submit">Post comment</button>
        </form>

        <hr>

        {% for row in rows %}
            <div style="border:1px solid #ccc; padding:10px; margin:10px;">
                <strong>{{ row["name"]|safe }}</strong>
                <p>{{ row["message"]|safe }}</p>
            </div>
        {% endfor %}

        <p><a href="/">Back</a></p>
        """,
        rows=rows,
    )


if __name__ == "__main__":
    if not DB_PATH.exists():
        init_db()
    app.run(host="127.0.0.1", port=5000, debug=True)
