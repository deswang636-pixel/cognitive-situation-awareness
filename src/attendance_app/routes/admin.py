"""Admin routes."""

from quart import Blueprint, Response, flash, g, redirect, render_template, request, url_for
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from attendance_app.models import (
    ClassGroup,
    CoachAssignment,
    Enrollment,
    NotificationLog,
    SessionEvent,
    Student,
    User,
    UserRole,
)
from attendance_app.security import admin_required, hash_password, validate_csrf
from attendance_app.services import (
    attendance_csv,
    attendance_report,
    generate_reminders,
    import_students_csv,
    invitation_email,
    parse_datetime,
)

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.get("/")
@admin_required
async def dashboard():
    """Admin dashboard."""
    counts = {
        "coaches": len((await g.db.scalars(select(User).where(User.role == UserRole.COACH))).all()),
        "students": len((await g.db.scalars(select(Student))).all()),
        "classes": len((await g.db.scalars(select(ClassGroup))).all()),
        "sessions": len((await g.db.scalars(select(SessionEvent))).all()),
    }
    return await render_template("admin/dashboard.html", counts=counts)


@bp.route("/coaches", methods=["GET", "POST"])
@admin_required
async def coaches():
    """List and create coaches."""
    if request.method == "POST":
        await validate_csrf()
        form = await request.form
        g.db.add(
            User(
                email=form["email"],
                name=form["name"],
                password_hash=hash_password(form.get("password", "coach123")),
                role=UserRole.COACH,
            )
        )
        try:
            await g.db.flush()
            await flash("Coach created", "success")
        except IntegrityError:
            await g.db.rollback()
            await flash("Coach email already exists", "error")
        return redirect(url_for("admin.coaches"))
    rows = (await g.db.scalars(select(User).where(User.role == UserRole.COACH))).all()
    return await render_template("admin/coaches.html", coaches=rows)


@bp.route("/students", methods=["GET", "POST"])
@admin_required
async def students():
    """List students and import CSV."""
    if request.method == "POST":
        await validate_csrf()
        form = await request.form
        result = await import_students_csv(g.db, form["csv_text"])
        await flash(
            f"Imported students: {result.created} created, {result.updated} updated", "success"
        )
        return redirect(url_for("admin.students"))
    rows = (await g.db.scalars(select(Student).order_by(Student.last_name))).all()
    return await render_template("admin/students.html", students=rows)


@bp.route("/classes", methods=["GET", "POST"])
@admin_required
async def classes():
    """List and create classes."""
    if request.method == "POST":
        await validate_csrf()
        form = await request.form
        g.db.add(ClassGroup(name=form["name"], description=form.get("description", "")))
        await flash("Class created", "success")
        return redirect(url_for("admin.classes"))
    rows = (
        await g.db.scalars(
            select(ClassGroup)
            .options(selectinload(ClassGroup.assignments), selectinload(ClassGroup.enrollments))
            .order_by(ClassGroup.name)
        )
    ).all()
    coaches = (await g.db.scalars(select(User).where(User.role == UserRole.COACH))).all()
    students = (await g.db.scalars(select(Student).order_by(Student.last_name))).all()
    return await render_template(
        "admin/classes.html",
        classes=rows,
        coaches=coaches,
        students=students,
    )


@bp.post("/classes/<int:class_id>/assign")
@admin_required
async def assign_coach(class_id: int):
    """Assign a coach to a class."""
    await validate_csrf()
    form = await request.form
    g.db.add(CoachAssignment(class_group_id=class_id, coach_id=int(form["coach_id"])))
    await flash("Coach assigned", "success")
    return redirect(url_for("admin.classes"))


@bp.post("/classes/<int:class_id>/enroll")
@admin_required
async def enroll_student(class_id: int):
    """Enroll a student in a class."""
    await validate_csrf()
    form = await request.form
    g.db.add(Enrollment(class_group_id=class_id, student_id=int(form["student_id"])))
    await flash("Student enrolled", "success")
    return redirect(url_for("admin.classes"))


@bp.route("/sessions", methods=["GET", "POST"])
@admin_required
async def sessions():
    """List and schedule sessions."""
    if request.method == "POST":
        await validate_csrf()
        form = await request.form
        g.db.add(
            SessionEvent(
                class_group_id=int(form["class_group_id"]),
                starts_at=parse_datetime(form["starts_at"]),
                topic=form["topic"],
                location=form.get("location", ""),
            )
        )
        await flash("Session scheduled", "success")
        return redirect(url_for("admin.sessions"))
    class_groups = (await g.db.scalars(select(ClassGroup).order_by(ClassGroup.name))).all()
    rows = (
        await g.db.scalars(
            select(SessionEvent)
            .options(selectinload(SessionEvent.class_group))
            .order_by(SessionEvent.starts_at)
        )
    ).all()
    return await render_template("admin/sessions.html", sessions=rows, class_groups=class_groups)


@bp.post("/sessions/<int:session_id>/invite")
@admin_required
async def invite_session(session_id: int):
    """Generate invitation emails for a session."""
    await validate_csrf()
    session_event = await g.db.get(SessionEvent, session_id)
    if session_event is None:
        return "missing session", 404
    enrollments = (
        await g.db.scalars(
            select(Enrollment)
            .where(Enrollment.class_group_id == session_event.class_group_id)
            .options(selectinload(Enrollment.student))
        )
    ).all()
    for enrollment in enrollments:
        await invitation_email(g.db, enrollment.student, session_event)
    await flash(f"Generated {len(enrollments)} invitations", "success")
    return redirect(url_for("admin.sessions"))


@bp.post("/reminders")
@admin_required
async def reminders():
    """Generate manual RSVP reminders."""
    await validate_csrf()
    count = await generate_reminders(g.db)
    await flash(f"Generated {count} reminders", "success")
    return redirect(url_for("admin.reports"))


@bp.get("/notifications")
@admin_required
async def notifications():
    """Show notification logs."""
    logs = (
        await g.db.scalars(
            select(NotificationLog)
            .options(
                selectinload(NotificationLog.student), selectinload(NotificationLog.session_event)
            )
            .order_by(NotificationLog.sent_at.desc())
        )
    ).all()
    return await render_template("admin/notifications.html", logs=logs)


@bp.get("/reports")
@admin_required
async def reports():
    """Display attendance reports."""
    rows = await attendance_report(g.db)
    return await render_template("admin/reports.html", rows=rows)


@bp.get("/reports/attendance.csv")
@admin_required
async def export_attendance():
    """Export attendance CSV."""
    csv_text = await attendance_csv(g.db)
    return Response(
        csv_text,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=attendance.csv"},
    )
