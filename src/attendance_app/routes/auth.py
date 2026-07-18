"""Authentication routes."""

from quart import Blueprint, flash, g, redirect, render_template, request, session, url_for
from sqlalchemy import select

from attendance_app.models import User
from attendance_app.security import validate_csrf, verify_password

bp = Blueprint("auth", __name__)


@bp.get("/")
async def index():
    """Redirect to the login page."""
    return redirect(url_for("auth.login"))


@bp.route("/login", methods=["GET", "POST"])
async def login():
    """Log in as admin or coach."""
    if request.method == "POST":
        await validate_csrf()
        form = await request.form
        user = await g.db.scalar(select(User).where(User.email == form["email"]))
        if user and user.active and verify_password(user.password_hash, form["password"]):
            session["user_id"] = user.id
            session["role"] = user.role
            session["user_name"] = user.name
            if user.role == "admin":
                return redirect(url_for("admin.dashboard"))
            return redirect(url_for("coach.dashboard"))
        await flash("Invalid email or password", "error")
    return await render_template("auth/login.html")


@bp.post("/logout")
async def logout():
    """Log out."""
    await validate_csrf()
    session.clear()
    return redirect(url_for("auth.login"))
