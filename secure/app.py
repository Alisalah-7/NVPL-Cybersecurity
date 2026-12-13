
import os
import sqlite3
import logging
import click

from pathlib import Path
from contextlib import closing

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from flask_limiter import Limiter
from flask_limiter.util import get_remote_address


app = Flask(__name__)

# Secure session configuration
app.config.update(
    SECRET_KEY=os.environ["NVPL_SECRET_KEY"],
    SESSION_COOKIE_NAME="nvpl_secure_session",
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax"
)

DB = Path(__file__).resolve().parent / "users.db"

HASH_METHOD = "scrypt:32768:8:3"
DUMMY_HASH = generate_password_hash(
    "unused-placeholder", method=HASH_METHOD
)

# Security logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

# NVPL-03: Authentication rate limiting
limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=[],
    storage_uri="memory://",
    headers_enabled=True
)


def init_db():
    with closing(sqlite3.connect(DB)) as conn:
        with conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL
                )
            """)

    DB.chmod(0o600)


# NVPL-02: Secure user creation
@app.cli.command("create-user")
def create_user():
    init_db()

    username = click.prompt("Username").strip()

    if not username or len(username) > 100:
        raise click.ClickException("Invalid username.")

    role = click.prompt(
        "Role",
        type=click.Choice(["administrator", "user"]),
        default="user"
    )

    password = click.prompt(
        "Password",
        hide_input=True,
        confirmation_prompt=True
    )

    if not 12 <= len(password) <= 256:
        raise click.ClickException(
            "Password must contain 12-256 characters."
        )

    password_hash = generate_password_hash(
        password,
        method=HASH_METHOD
    )

    try:
        with closing(sqlite3.connect(DB)) as conn:
            with conn:
                conn.execute(
                    """
                    INSERT INTO users
                    (username, password_hash, role)
                    VALUES (?, ?, ?)
                    """,
                    (username, password_hash, role)
                )

        click.echo("User created successfully.")

    except sqlite3.IntegrityError:
        raise click.ClickException(
            "Username already exists."
        )


@app.route("/")
def index():
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
@limiter.limit("5 per minute", methods=["POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username", "")
        password = request.form.get("password", "")

        if len(username) > 100 or len(password) > 256:
            return render_template(
                "login.html",
                error="Invalid username or password."
            ), 401

        try:

            # NVPL-01: Parameterized SQL query
            with closing(sqlite3.connect(DB)) as conn:
                conn.row_factory = sqlite3.Row

                user = conn.execute(
                    "SELECT * FROM users WHERE username = ?",
                    (username,)
                ).fetchone()

            # NVPL-02: Secure password verification
            stored_hash = (
                user["password_hash"]
                if user is not None
                else DUMMY_HASH
            )

            valid_password = check_password_hash(
                stored_hash, password
            )

            if user is not None and valid_password:

                session.clear()
                session["username"] = user["username"]
                session["role"] = user["role"]

                app.logger.info(
                    "Successful authentication"
                )

                return redirect(url_for("dashboard"))

            app.logger.warning(
                "Failed authentication attempt"
            )

            return render_template(
                "login.html",
                error="Invalid username or password."
            ), 401

        except sqlite3.Error:

            # NVPL-04: Secure exception handling
            app.logger.exception(
                "Internal authentication database error"
            )

            return render_template(
                "login.html",
                error="An internal error occurred. Please try again."
            ), 500

    return render_template("login.html")


@app.errorhandler(429)
def rate_limit_exceeded(error):

    app.logger.warning(
        "Authentication rate limit exceeded"
    )

    return render_template(
        "login.html",
        error="Too many login attempts. Please try again later."
    ), 429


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

    app.run(
        host="192.168.1.68",
        port=5001,
        debug=False
    )
