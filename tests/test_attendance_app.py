import re
from pathlib import Path

import pytest
from sqlalchemy import select

from attendance_app import db as database
from attendance_app.app import create_app
from attendance_app.config import AppConfig
from attendance_app.db import Base, get_session_factory
from attendance_app.models import (
    AttendanceRecord,
    NotificationLog,
    NotificationType,
    SessionEvent,
    Student,
    User,
    UserRole,
)
from attendance_app.security import hash_password


@pytest.fixture()
async def web_app(tmp_path: Path):
    database_url = f"sqlite+aiosqlite:///{tmp_path / 'test.db'}"
    app = create_app(
        AppConfig(
            secret_key="test-secret",
            database_url=database_url,
            testing=True,
            session_cookie_name="test_session",
            rsvp_salt="test-rsvp",
            reminder_salt="test-reminder",
        )
    )
    async with app.app_context():
        factory = get_session_factory()
        async with factory() as session:
            assert database.engine is not None
            async with database.engine.begin() as connection:
                await connection.run_sync(Base.metadata.create_all)
            session.add(
                User(
                    email="admin@example.com",
                    name="Admin",
                    password_hash=hash_password("admin123"),
                    role=UserRole.ADMIN,
                )
            )
            await session.commit()
    yield app


def _csrf(html: str) -> str:
    match = re.search(r'name="csrf_token" value="([^"]+)"', html)
    assert match is not None
    return match.group(1)


async def _login(client, email: str, password: str) -> None:
    response = await client.get("/login")
    token = _csrf((await response.get_data()).decode())
    response = await client.post(
        "/login",
        form={"email": email, "password": password, "csrf_token": token},
        follow_redirects=True,
    )
    assert response.status_code == 200


async def _page_token(client, path: str) -> str:
    response = await client.get(path)
    assert response.status_code == 200
    return _csrf((await response.get_data()).decode())


@pytest.mark.asyncio
async def test_health_endpoint(web_app) -> None:
    client = web_app.test_client()

    response = await client.get("/health")

    assert response.status_code == 200
    assert await response.get_json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_full_attendance_management_flow(web_app) -> None:
    client = web_app.test_client()

    await _login(client, "admin@example.com", "admin123")

    token = await _page_token(client, "/admin/coaches")
    response = await client.post(
        "/admin/coaches",
        form={
            "name": "Coach Carter",
            "email": "coach@example.com",
            "password": "coach123",
            "csrf_token": token,
        },
        follow_redirects=True,
    )
    assert response.status_code == 200

    token = await _page_token(client, "/admin/students")
    response = await client.post(
        "/admin/students",
        form={
            "csv_text": (
                "external_id,first_name,last_name,email\n" "S001,Ada,Lovelace,ada@example.com\n"
            ),
            "csrf_token": token,
        },
        follow_redirects=True,
    )
    assert b"Ada Lovelace" in await response.get_data()

    token = await _page_token(client, "/admin/classes")
    response = await client.post(
        "/admin/classes",
        form={"name": "CS6795", "description": "Cognitive Science", "csrf_token": token},
        follow_redirects=True,
    )
    assert response.status_code == 200

    async with web_app.app_context():
        factory = get_session_factory()
        async with factory() as session:
            coach = await session.scalar(select(User).where(User.email == "coach@example.com"))
            student = await session.scalar(select(Student).where(Student.external_id == "S001"))
            assert coach is not None
            assert student is not None
            class_id = 1
            coach_id = coach.id
            student_id = student.id

    token = await _page_token(client, "/admin/classes")
    await client.post(
        f"/admin/classes/{class_id}/assign",
        form={"coach_id": str(coach_id), "csrf_token": token},
        follow_redirects=True,
    )
    token = await _page_token(client, "/admin/classes")
    await client.post(
        f"/admin/classes/{class_id}/enroll",
        form={"student_id": str(student_id), "csrf_token": token},
        follow_redirects=True,
    )

    token = await _page_token(client, "/admin/sessions")
    response = await client.post(
        "/admin/sessions",
        form={
            "class_group_id": str(class_id),
            "topic": "Mental Models",
            "starts_at": "2026-07-12T10:00",
            "location": "Online",
            "csrf_token": token,
        },
        follow_redirects=True,
    )
    assert b"Mental Models" in await response.get_data()

    async with web_app.app_context():
        factory = get_session_factory()
        async with factory() as session:
            session_event = await session.scalar(select(SessionEvent))
            assert session_event is not None
            session_id = session_event.id

    token = await _page_token(client, "/admin/sessions")
    await client.post(
        f"/admin/sessions/{session_id}/invite",
        form={"csrf_token": token},
        follow_redirects=True,
    )
    async with web_app.app_context():
        factory = get_session_factory()
        async with factory() as session:
            invitation = await session.scalar(
                select(NotificationLog).where(
                    NotificationLog.notification_type == NotificationType.INVITATION
                )
            )
            assert invitation is not None
            token_match = re.search(r"/rsvp/(\S+)", invitation.body)
            assert token_match is not None
            rsvp_token = token_match.group(1)

    response = await client.get(f"/rsvp/{rsvp_token}")
    page = (await response.get_data()).decode()
    token = _csrf(page)
    response = await client.post(
        f"/rsvp/{rsvp_token}",
        form={"status": "yes", "csrf_token": token},
        follow_redirects=True,
    )
    assert b"Current response: yes" in await response.get_data()
    token = _csrf((await response.get_data()).decode())
    response = await client.post(
        f"/rsvp/{rsvp_token}",
        form={"status": "no", "csrf_token": token},
        follow_redirects=True,
    )
    assert b"Current response: no" in await response.get_data()

    token = await _page_token(client, "/admin/")
    await client.post("/logout", form={"csrf_token": token})
    await _login(client, "coach@example.com", "coach123")

    response = await client.get(f"/coach/sessions/{session_id}/roster")
    assert b"Ada Lovelace" in await response.get_data()
    token = _csrf((await response.get_data()).decode())
    await client.post(
        f"/coach/sessions/{session_id}/attendance",
        form={"student_id": str(student_id), "status": "present", "csrf_token": token},
        follow_redirects=True,
    )
    async with web_app.app_context():
        factory = get_session_factory()
        async with factory() as session:
            attendance = await session.scalar(select(AttendanceRecord))
            assert attendance is not None
            assert attendance.status == "present"

    token = await _page_token(client, "/coach/")
    await client.post("/logout", form={"csrf_token": token})
    await _login(client, "admin@example.com", "admin123")

    response = await client.get("/admin/reports")
    assert b"present" in await response.get_data()
    response = await client.get("/admin/reports/attendance.csv")
    assert response.status_code == 200
    assert b"Ada Lovelace" in await response.get_data()

    token = await _page_token(client, "/admin/reports")
    await client.post("/admin/reminders", form={"csrf_token": token}, follow_redirects=True)
    token = await _page_token(client, "/admin/reports")
    await client.post("/admin/reminders", form={"csrf_token": token}, follow_redirects=True)
    async with web_app.app_context():
        factory = get_session_factory()
        async with factory() as session:
            reminders = (
                await session.scalars(
                    select(NotificationLog).where(
                        NotificationLog.notification_type == NotificationType.REMINDER
                    )
                )
            ).all()
            assert len(reminders) == 0
