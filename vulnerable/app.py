
from flask import Flask, render_template, request, redirect, session, url_for
from pathlib import Path
import sqlite3
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)

DB = Path(__file__).resolve().parent / "users.db"


def init_db():
    with sqlite3.connect(DB) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL
            )
        """)

        conn.executemany("""
            INSERT OR IGNORE INTO users
            (username, password, role)
            VALUES (?, ?, ?)
        """, [
            ("admin", "admin123", "administrator"),
            ("john", "password123", "user"),
            ("alice", "alice123", "user")
        ])


@app.route("/")
def index():
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        query = (
            f"SELECT * FROM users "
            f"WHERE username = '{username}' "
            f"AND password = '{password}'"
        )

        try:
            with sqlite3.connect(DB) as conn:
                conn.row_factory = sqlite3.Row
                user = conn.execute(query).fetchone()

            if user:
                session.clear()
                session["username"] = user["username"]
                session["role"] = user["role"]

                return redirect(url_for("dashboard"))

            return render_template(
                "login.html",
                error="Invalid username or password."
            ), 401

        except sqlite3.Error as e:
            return render_template(
                "login.html",
                error=f"Database error: {e}"
            ), 500

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    if "username" not in session:
        return redirect(url_for("login"))

    return render_template(
        "dashboard.html",
        username=session["username"],
        role=session["role"]
    )


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    init_db()
    app.run(host="192.168.1.68", port=80, debug=False)
