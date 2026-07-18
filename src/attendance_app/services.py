"""Application services for import, email, reminders, and reports."""

import csv
from dataclasses import dataclass
from datetime import UTC, datetime
from io import StringIO

from quart import url_for
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from attendance_app.models import (
    RSVP,
    AttendanceRecord,
    ClassGroup,
    Enrollment,
    NotificationLog,
    NotificationType,
    RSVPStatus,
    SessionEvent,
    Student,
)
from attendance_app.security import sign_rsvp


@dataclass(frozen=True)
class ImportResult:
    """CSV import result."""

    created: int
    updated: int


async def import_students_csv(session: AsyncSession, csv_text: str) -> ImportResult:
    """Import students from CSV with columns external_id,first_name,last_name,email."""
    reader = csv.DictReader(StringIO(csv_text))
    created = 0
    updated = 0
    for row in reader:
        external_id = row["external_id"].strip()
        existing = await session.scalar(select(Student).where(Student.external_id == external_id))
        if existing is None:
            session.add(
                Student(
                    external_id=external_id,
                    first_name=row["first_name"].strip(),
                    last_name=row["last_name"].strip(),
                    email=row["email"].strip(),
                )
            )
            created += 1
        else:
            existing.first_name = row["first_name"].strip()
            existing.last_name = row["last_name"].strip()
            existing.email = row["email"].strip()
            updated += 1
    return ImportResult(created=created, updated=updated)


async def ensure_rsvp(session: AsyncSession, student_id: int, session_event_id: int) -> RSVP:
    """Return or create an RSVP row."""
    rsvp = await session.scalar(
        select(RSVP).where(
            RSVP.student_id == student_id,
            RSVP.session_event_id == session_event_id,
        )
    )
    if rsvp is None:
        rsvp = RSVP(student_id=student_id, session_event_id=session_event_id)
        session.add(rsvp)
        await session.flush()
    return rsvp


async def invitation_email(
    session: AsyncSession,
    student: Student,
    session_event: SessionEvent,
) -> NotificationLog:
    """Generate and log an invitation email."""
    token = sign_rsvp(student.id, session_event.id)
    link = url_for("rsvp.respond", token=token, _external=True)
    await ensure_rsvp(session, student.id, session_event.id)
    existing = await session.scalar(
        select(NotificationLog).where(
            NotificationLog.student_id == student.id,
            NotificationLog.session_event_id == session_event.id,
            NotificationLog.notification_type == NotificationType.INVITATION,
        )
    )
    if existing is not None:
        return existing
    log = NotificationLog(
        student_id=student.id,
        session_event_id=session_event.id,
        notification_type=NotificationType.INVITATION,
        recipient_email=student.email,
        subject=f"RSVP requested: {session_event.topic}",
        body=f"Hello {student.full_name}, RSVP here: {link}",
        token_digest=token[-16:],
    )
    session.add(log)
    return log


async def generate_reminders(session: AsyncSession) -> int:
    """Generate idempotent reminder notification logs for pending RSVPs."""
    result = await session.execute(
        select(RSVP, Student, SessionEvent)
        .join(Student, RSVP.student_id == Student.id)
        .join(SessionEvent, RSVP.session_event_id == SessionEvent.id)
        .where(RSVP.status == RSVPStatus.PENDING)
    )
    created = 0
    for _rsvp, student, session_event in result.all():
        existing = await session.scalar(
            select(NotificationLog).where(
                NotificationLog.student_id == student.id,
                NotificationLog.session_event_id == session_event.id,
                NotificationLog.notification_type == NotificationType.REMINDER,
            )
        )
        if existing is not None:
            continue
        token = sign_rsvp(student.id, session_event.id)
        session.add(
            NotificationLog(
                student_id=student.id,
                session_event_id=session_event.id,
                notification_type=NotificationType.REMINDER,
                recipient_email=student.email,
                subject=f"Reminder: RSVP for {session_event.topic}",
                body=(
                    "Please update your RSVP: "
                    f"{url_for('rsvp.respond', token=token, _external=True)}"
                ),
                token_digest=token[-16:],
            )
        )
        created += 1
    return created


async def attendance_csv(session: AsyncSession) -> str:
    """Export attendance records as CSV."""
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["session_id", "topic", "student", "email", "status", "recorded_at"])
    result = await session.execute(
        select(AttendanceRecord, Student, SessionEvent)
        .join(Student, AttendanceRecord.student_id == Student.id)
        .join(SessionEvent, AttendanceRecord.session_event_id == SessionEvent.id)
        .order_by(SessionEvent.starts_at, Student.last_name)
    )
    for record, student, session_event in result.all():
        writer.writerow(
            [
                session_event.id,
                session_event.topic,
                student.full_name,
                student.email,
                record.status,
                record.recorded_at.isoformat(),
            ]
        )
    return output.getvalue()


async def attendance_report(session: AsyncSession) -> list[dict[str, object]]:
    """Return attendance report rows."""
    result = await session.execute(
        select(ClassGroup, SessionEvent, Student, AttendanceRecord)
        .join(SessionEvent, SessionEvent.class_group_id == ClassGroup.id)
        .join(Enrollment, Enrollment.class_group_id == ClassGroup.id)
        .join(Student, Enrollment.student_id == Student.id)
        .outerjoin(
            AttendanceRecord,
            (AttendanceRecord.student_id == Student.id)
            & (AttendanceRecord.session_event_id == SessionEvent.id),
        )
        .order_by(ClassGroup.name, SessionEvent.starts_at, Student.last_name)
    )
    rows = []
    for class_group, session_event, student, attendance in result.all():
        rows.append(
            {
                "class": class_group.name,
                "session": session_event.topic,
                "student": student.full_name,
                "status": attendance.status if attendance else "unrecorded",
            }
        )
    return rows


def parse_datetime(value: str) -> datetime:
    """Parse datetime-local form input."""
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed
