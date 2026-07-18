"""Authentication, authorization, CSRF, and token helpers."""

from collections.abc import Awaitable, Callable
from functools import wraps
from secrets import token_urlsafe
from typing import Any, ParamSpec, TypeVar

from itsdangerous import BadSignature, URLSafeTimedSerializer
from quart import abort, current_app, redirect, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from attendance_app.models import UserRole

P = ParamSpec("P")
R = TypeVar("R")


def hash_password(password: str) -> str:
    """Hash a password."""
    return generate_password_hash(password)


def verify_password(password_hash: str, password: str) -> bool:
    """Verify a password against a hash."""
    return check_password_hash(password_hash, password)


def csrf_token() -> str:
    """Return a stable per-session CSRF token."""
    if "csrf_token" not in session:
        session["csrf_token"] = token_urlsafe(32)
    return str(session["csrf_token"])


async def validate_csrf() -> None:
    """Validate a submitted CSRF token."""
    form = await request.form
    if form.get("csrf_token") != session.get("csrf_token"):
        abort(400)


def login_required(
    view: Callable[P, Awaitable[R]],
) -> Callable[P, Awaitable[R]]:
    """Require any authenticated user."""

    @wraps(view)
    async def wrapped(*args: P.args, **kwargs: P.kwargs) -> R:
        if "user_id" not in session:
            return redirect(url_for("auth.login"))  # type: ignore[return-value]
        return await view(*args, **kwargs)

    return wrapped


def role_required(
    role: UserRole,
) -> Callable[[Callable[P, Awaitable[R]]], Callable[P, Awaitable[R]]]:
    """Require a specific role."""

    def decorator(view: Callable[P, Awaitable[R]]) -> Callable[P, Awaitable[R]]:
        @wraps(view)
        async def wrapped(*args: P.args, **kwargs: P.kwargs) -> R:
            if "user_id" not in session:
                return redirect(url_for("auth.login"))  # type: ignore[return-value]
            if session.get("role") != role:
                abort(403)
            return await view(*args, **kwargs)

        return wrapped

    return decorator


admin_required = role_required(UserRole.ADMIN)
coach_required = role_required(UserRole.COACH)


def make_serializer() -> URLSafeTimedSerializer:
    """Build a serializer from the app secret."""
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"])


def sign_rsvp(student_id: int, session_event_id: int) -> str:
    """Create a signed RSVP token."""
    serializer = make_serializer()
    return serializer.dumps(
        {"student_id": student_id, "session_event_id": session_event_id},
        salt=current_app.config["RSVP_SALT"],
    )


def verify_rsvp_token(token: str, max_age: int = 60 * 60 * 24 * 14) -> dict[str, Any]:
    """Verify and decode a signed RSVP token."""
    serializer = make_serializer()
    try:
        data = serializer.loads(token, salt=current_app.config["RSVP_SALT"], max_age=max_age)
    except BadSignature:
        abort(400)
    if not isinstance(data, dict):
        abort(400)
    return data
