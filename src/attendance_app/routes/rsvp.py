"""Signed RSVP routes."""

from datetime import UTC, datetime

from quart import Blueprint, g, redirect, render_template, request, url_for
from sqlalchemy.orm import selectinload

from attendance_app.models import RSVPStatus, SessionEvent, Student
from attendance_app.security import validate_csrf, verify_rsvp_token
from attendance_app.services import ensure_rsvp

bp = Blueprint("rsvp", __name__, url_prefix="/rsvp")


@bp.route("/<token>", methods=["GET", "POST"])
async def respond(token: str):
    """Display and update an RSVP response."""
    data = verify_rsvp_token(token)
    student = await g.db.get(Student, int(data["student_id"]))
    session_event = await g.db.get(
        SessionEvent,
        int(data["session_event_id"]),
        options=[selectinload(SessionEvent.class_group)],
    )
    if student is None or session_event is None:
        return "RSVP target not found", 404
    rsvp = await ensure_rsvp(g.db, student.id, session_event.id)
    if request.method == "POST":
        await validate_csrf()
        form = await request.form
        rsvp.status = RSVPStatus(form["status"])
        rsvp.responded_at = datetime.now(UTC)
        return redirect(url_for("rsvp.respond", token=token))
    return await render_template(
        "rsvp/respond.html",
        token=token,
        student=student,
        session_event=session_event,
        rsvp=rsvp,
        statuses=[RSVPStatus.YES, RSVPStatus.NO, RSVPStatus.MAYBE],
    )
