"""Coach routes."""

from quart import Blueprint, g, redirect, render_template, request, session, url_for
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from attendance_app.models import (
    AttendanceRecord,
    AttendanceStatus,
    CoachAssignment,
    Enrollment,
    SessionEvent,
)
from attendance_app.security import coach_required, validate_csrf

bp = Blueprint("coach", __name__, url_prefix="/coach")


@bp.get("/")
@coach_required
async def dashboard():
    """Coach dashboard."""
    rows = (
        await g.db.scalars(
            select(SessionEvent)
            .join(CoachAssignment, CoachAssignment.class_group_id == SessionEvent.class_group_id)
            .where(CoachAssignment.coach_id == session["user_id"])
            .options(selectinload(SessionEvent.class_group))
            .order_by(SessionEvent.starts_at)
        )
    ).all()
    return await render_template("coach/dashboard.html", sessions=rows)


@bp.get("/sessions/<int:session_id>/roster")
@coach_required
async def roster(session_id: int):
    """Show roster for a session."""
    session_event = await g.db.get(
        SessionEvent, session_id, options=[selectinload(SessionEvent.class_group)]
    )
    if session_event is None:
        return "missing session", 404
    enrollments = (
        await g.db.scalars(
            select(Enrollment)
            .where(Enrollment.class_group_id == session_event.class_group_id)
            .options(selectinload(Enrollment.student))
        )
    ).all()
    attendance = (
        await g.db.scalars(
            select(AttendanceRecord).where(AttendanceRecord.session_event_id == session_id)
        )
    ).all()
    by_student = {row.student_id: row for row in attendance}
    return await render_template(
        "coach/roster.html",
        session_event=session_event,
        enrollments=enrollments,
        attendance=by_student,
        statuses=list(AttendanceStatus),
    )


@bp.post("/sessions/<int:session_id>/attendance")
@coach_required
async def record_attendance(session_id: int):
    """Record attendance for one student."""
    await validate_csrf()
    form = await request.form
    student_id = int(form["student_id"])
    status = AttendanceStatus(form["status"])
    existing = await g.db.scalar(
        select(AttendanceRecord).where(
            AttendanceRecord.student_id == student_id,
            AttendanceRecord.session_event_id == session_id,
        )
    )
    if existing is None:
        g.db.add(
            AttendanceRecord(
                student_id=student_id,
                session_event_id=session_id,
                status=status,
                recorded_by_id=session["user_id"],
            )
        )
    else:
        existing.status = status
        existing.recorded_by_id = session["user_id"]
    return redirect(url_for("coach.roster", session_id=session_id))


@bp.get("/attendance")
@coach_required
async def attendance_history():
    """Show coach attendance history."""
    rows = (
        await g.db.scalars(
            select(AttendanceRecord)
            .where(AttendanceRecord.recorded_by_id == session["user_id"])
            .options(
                selectinload(AttendanceRecord.student),
                selectinload(AttendanceRecord.session_event),
            )
            .order_by(AttendanceRecord.recorded_at.desc())
        )
    ).all()
    return await render_template("coach/attendance_history.html", rows=rows)
