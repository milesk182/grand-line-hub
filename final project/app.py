import os

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from helpers import apology, login_required

# Configure application
app = Flask(__name__)

# Custom Jinja filter to format One Piece bounties (e.g., 3,000,000,000)


def beli(value):
    """Format value as Beli."""
    if not value:
        return "0"
    return f"{int(value):,}"


app.jinja_env.filters["beli"] = beli

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///grandline.db")


@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
@login_required
def index():
    """Home dashboard with live stats"""
    user_id = session["user_id"]

    character_count = db.execute("SELECT COUNT(*) AS count FROM characters")[0]["count"]
    recruit_count = db.execute("SELECT COUNT(*) AS count FROM recruits")[0]["count"]

    total_arcs = db.execute("SELECT COUNT(*) AS count FROM arcs WHERE is_filler = 0")[0]["count"]
    completed_arcs = db.execute(
        """SELECT COUNT(*) AS count
           FROM user_progress up
           JOIN arcs a ON up.arc_id = a.id
           WHERE up.user_id = ? AND a.is_filler = 0""",
        user_id
    )[0]["count"]
    progress_pct = round((completed_arcs / total_arcs) * 100) if total_arcs else 0

    return render_template(
        "index.html",
        character_count=character_count,
        recruit_count=recruit_count,
        completed_arcs=completed_arcs,
        total_arcs=total_arcs,
        progress_pct=progress_pct,
    )


@app.route("/characters")
@login_required
def characters():
    """Searchable character directory"""
    query = request.args.get("q", "").strip()
    if query:
        rows = db.execute(
            "SELECT * FROM characters WHERE name LIKE ? OR alias LIKE ? OR affiliation LIKE ? ORDER BY bounty DESC",
            f"%{query}%", f"%{query}%", f"%{query}%"
        )
    else:
        rows = db.execute("SELECT * FROM characters ORDER BY bounty DESC")

    bookmarked_ids = set()
    if session.get("user_id"):
        bm_rows = db.execute(
            "SELECT character_id FROM bookmarks WHERE user_id = ?",
            session["user_id"],
        )
        bookmarked_ids = {r["character_id"] for r in bm_rows}

    return render_template(
        "characters.html",
        characters=rows,
        query=query,
        bookmarked_ids=bookmarked_ids,
    )


@app.route("/favorites")
@login_required
def favorites():
    """Display the logged-in user's bookmarked characters"""
    user_id = session["user_id"]
    characters = db.execute(
        """SELECT c.*
           FROM characters c
           JOIN bookmarks b ON c.id = b.character_id
           WHERE b.user_id = ?
           ORDER BY c.bounty DESC""",
        user_id,
    )
    return render_template("favorites.html", characters=characters)


@app.route("/bookmarks/toggle/<int:character_id>", methods=["POST"])
@login_required
def toggle_bookmark(character_id):
    """Toggle a character bookmark for the current user"""
    user_id = session["user_id"]
    existing = db.execute(
        "SELECT id FROM bookmarks WHERE user_id = ? AND character_id = ?",
        user_id, character_id,
    )

    if existing:
        db.execute(
            "DELETE FROM bookmarks WHERE user_id = ? AND character_id = ?",
            user_id, character_id,
        )
        bookmarked = False
    else:
        db.execute(
            "INSERT INTO bookmarks (user_id, character_id) VALUES (?, ?)",
            user_id, character_id,
        )
        bookmarked = True

    if request.headers.get("X-Requested-With") == "fetch":
        return {"bookmarked": bookmarked}

    return redirect(request.referrer or "/characters")


@app.route("/crew")
@login_required
def crew():
    """Straw Hat crew page"""
    return render_template("crew.html")


@app.route("/arcs")
@login_required
def arcs():
    """Story arcs page"""
    return render_template("arcs.html")


@app.route("/join", methods=["GET", "POST"])
@login_required
def join():
    """Join the crew / Grand Fleet roster"""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        role = request.form.get("role", "").strip()
        devil_fruit = request.form.get("devil_fruit", "None").strip() or "None"
        dream = request.form.get("dream", "").strip()

        if not name or not role:
            return apology("must provide name and role", 400)

        db.execute(
            "INSERT INTO recruits (name, role, devil_fruit, dream) VALUES (?, ?, ?, ?)",
            name, role, devil_fruit, dream
        )
        flash(f"Welcome aboard the Grand Fleet, {name}!")
        return redirect("/join")

    recruits = db.execute("SELECT * FROM recruits ORDER BY created_at DESC")
    return render_template("join.html", recruits=recruits)


@app.route("/join/delete/<int:recruit_id>", methods=["POST"])
@login_required
def delete_recruit(recruit_id):
    """Remove a recruit from the Grand Fleet roster"""
    db.execute("DELETE FROM recruits WHERE id = ?", recruit_id)
    flash("Recruit removed from the Grand Fleet.")
    return redirect("/join")


@app.route("/tracker")
@login_required
def tracker():
    """One Piece Watch Guide & Progress Tracker"""
    hide_filler = request.args.get("hide_filler") == "1"
    user_id = session["user_id"]

    if hide_filler:
        arcs_list = db.execute("SELECT * FROM arcs WHERE is_filler = 0 ORDER BY id")
    else:
        arcs_list = db.execute("SELECT * FROM arcs ORDER BY id")

    completed_rows = db.execute(
        "SELECT arc_id FROM user_progress WHERE user_id = ?", user_id
    )
    completed_ids = {row["arc_id"] for row in completed_rows}

    total_arcs = len(arcs_list)
    completed_count = sum(1 for a in arcs_list if a["id"] in completed_ids)
    progress_pct = round((completed_count / total_arcs) * 100) if total_arcs else 0

    return render_template(
        "tracker.html",
        arcs=arcs_list,
        completed_ids=completed_ids,
        hide_filler=hide_filler,
        total_arcs=total_arcs,
        completed_count=completed_count,
        progress_pct=progress_pct,
    )


@app.route("/tracker/toggle/<int:arc_id>", methods=["POST"])
@login_required
def toggle_arc(arc_id):
    """Toggle completion status of an arc for the current user"""
    user_id = session["user_id"]
    existing = db.execute(
        "SELECT id FROM user_progress WHERE user_id = ? AND arc_id = ?",
        user_id, arc_id
    )

    if existing:
        db.execute(
            "DELETE FROM user_progress WHERE user_id = ? AND arc_id = ?",
            user_id, arc_id
        )
        completed = False
    else:
        db.execute(
            "INSERT INTO user_progress (user_id, arc_id) VALUES (?, ?)",
            user_id, arc_id
        )
        completed = True

    hide_filler = request.form.get("hide_filler", "") == "1"

    # If called via JavaScript fetch(), return updated progress JSON without reloading
    if request.headers.get("X-Requested-With") == "fetch":
        if hide_filler:
            arcs_list = db.execute("SELECT id FROM arcs WHERE is_filler = 0")
        else:
            arcs_list = db.execute("SELECT id FROM arcs")
        completed_rows = db.execute(
            "SELECT arc_id FROM user_progress WHERE user_id = ?", user_id
        )
        completed_ids = {row["arc_id"] for row in completed_rows}
        total_arcs = len(arcs_list)
        completed_count = sum(1 for a in arcs_list if a["id"] in completed_ids)
        progress_pct = round((completed_count / total_arcs) * 100) if total_arcs else 0

        return {
            "completed": completed,
            "completed_count": completed_count,
            "total_arcs": total_arcs,
            "progress_pct": progress_pct,
        }

    if hide_filler:
        return redirect("/tracker?hide_filler=1")
    return redirect("/tracker")


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""
    session.clear()

    if request.method == "POST":
        if not request.form.get("username"):
            return apology("must provide username", 403)
        elif not request.form.get("password"):
            return apology("must provide password", 403)

        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", request.form.get("username")
        )

        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], request.form.get("password")
        ):
            return apology("invalid username and/or password", 403)

        session["user_id"] = rows[0]["id"]
        return redirect("/")

    return render_template("login.html")


@app.route("/logout")
def logout():
    """Log user out"""
    session.clear()
    return redirect("/")


@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")

        if not username:
            return apology("must provide username", 400)
        if not password:
            return apology("must provide password", 400)
        if password != confirmation:
            return apology("passwords do not match", 400)

        hash_pw = generate_password_hash(password)
        try:
            user_id = db.execute(
                "INSERT INTO users (username, hash) VALUES (?, ?)",
                username, hash_pw
            )
        except ValueError:
            return apology("username already exists", 400)

        session["user_id"] = user_id
        return redirect("/")

    return render_template("register.html")
