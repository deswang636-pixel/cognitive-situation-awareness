"""Database models for attendance and RSVP workflows."""

from datetime import datetime
from enum import StrEnum

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from attendance_app.db import Base


class UserRole(StrEnum):
    """Application roles."""

    ADMIN = "admin"
    COACH = "coach"


class AttendanceStatus(StrEnum):
    """Attendance states for a scheduled session."""

    PRESENT = "present"
    ABSENT = "absent"
    EXCUSED = "excused"


class RSVPStatus(StrEnum):
    """RSVP response states."""

    PENDING = "pending"
    YES = "yes"
    NO = "no"
    MAYBE = "maybe"


class NotificationType(StrEnum):
    """Notification log types."""

    INVITATION = "invitation"
    REMINDER = "reminder"


class User(Base):
    """Admin or coach user."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    coach_assignments: Mapped[list["CoachAssignment"]] = relationship(back_populates="coach")


class Student(Base):
    """Student managed by admins and coaches."""

    __tablename__ = "students"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    external_id: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    enrollments: Mapped[list["Enrollment"]] = relationship(back_populates="student")

    @property
    def full_name(self) -> str:
        """Return the student's display name."""
        return f"{self.first_name} {self.last_name}"


class ClassGroup(Base):
    """A class or cohort."""

    __tablename__ = "class_groups"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    assignments: Mapped[list["CoachAssignment"]] = relationship(back_populates="class_group")
    enrollments: Mapped[list["Enrollment"]] = relationship(back_populates="class_group")
    sessions: Mapped[list["SessionEvent"]] = relationship(back_populates="class_group")


class CoachAssignment(Base):
    """Coach assignment to a class."""

    __tablename__ = "coach_assignments"
    __table_args__ = (UniqueConstraint("coach_id", "class_group_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    coach_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    class_group_id: Mapped[int] = mapped_column(ForeignKey("class_groups.id"), nullable=False)

    coach: Mapped[User] = relationship(back_populates="coach_assignments")
    class_group: Mapped[ClassGroup] = relationship(back_populates="assignments")


class Enrollment(Base):
    """Student enrollment in a class."""

    __tablename__ = "enrollments"
    __table_args__ = (UniqueConstraint("student_id", "class_group_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"), nullable=False)
    class_group_id: Mapped[int] = mapped_column(ForeignKey("class_groups.id"), nullable=False)

    student: Mapped[Student] = relationship(back_populates="enrollments")
    class_group: Mapped[ClassGroup] = relationship(back_populates="enrollments")


class SessionEvent(Base):
    """Scheduled class session."""

    __tablename__ = "session_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    class_group_id: Mapped[int] = mapped_column(ForeignKey("class_groups.id"), nullable=False)
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    topic: Mapped[str] = mapped_column(String(255), nullable=False)
    location: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    class_group: Mapped[ClassGroup] = relationship(back_populates="sessions")
    attendance_records: Mapped[list["AttendanceRecord"]] = relationship(
        back_populates="session_event"
    )
    rsvps: Mapped[list["RSVP"]] = relationship(back_populates="session_event")


class AttendanceRecord(Base):
    """Attendance record for one student and one session."""

    __tablename__ = "attendance_records"
    __table_args__ = (UniqueConstraint("student_id", "session_event_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"), nullable=False)
    session_event_id: Mapped[int] = mapped_column(ForeignKey("session_events.id"), nullable=False)
    status: Mapped[AttendanceStatus] = mapped_column(Enum(AttendanceStatus), nullable=False)
    recorded_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    student: Mapped[Student] = relationship()
    session_event: Mapped[SessionEvent] = relationship(back_populates="attendance_records")
    recorded_by: Mapped[User | None] = relationship()


class RSVP(Base):
    """RSVP response for one student and one session."""

    __tablename__ = "rsvps"
    __table_args__ = (UniqueConstraint("student_id", "session_event_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"), nullable=False)
    session_event_id: Mapped[int] = mapped_column(ForeignKey("session_events.id"), nullable=False)
    status: Mapped[RSVPStatus] = mapped_column(
        Enum(RSVPStatus), default=RSVPStatus.PENDING, nullable=False
    )
    responded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    student: Mapped[Student] = relationship()
    session_event: Mapped[SessionEvent] = relationship(back_populates="rsvps")


class NotificationLog(Base):
    """Idempotent notification log."""

    __tablename__ = "notification_logs"
    __table_args__ = (UniqueConstraint("student_id", "session_event_id", "notification_type"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"), nullable=False)
    session_event_id: Mapped[int] = mapped_column(ForeignKey("session_events.id"), nullable=False)
    notification_type: Mapped[NotificationType] = mapped_column(
        Enum(NotificationType), nullable=False
    )
    recipient_email: Mapped[str] = mapped_column(String(255), nullable=False)
    subject: Mapped[str] = mapped_column(String(255), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    token_digest: Mapped[str] = mapped_column(String(255), nullable=False)
    sent_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    student: Mapped[Student] = relationship()
    session_event: Mapped[SessionEvent] = relationship()
