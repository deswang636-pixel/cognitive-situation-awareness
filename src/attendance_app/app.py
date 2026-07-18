"""Quart app factory."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime

from quart import Quart, g, jsonify
from sqlalchemy import select

from attendance_app import db as database
from attendance_app.config import AppConfig, load_config
from attendance_app.db import Base, close_db, get_session_factory, init_db
from attendance_app.models import User, UserRole
from attendance_app.routes import admin, auth, coach, rsvp
from attendance_app.security import csrf_token, hash_password
from attendance_app.services import generate_reminders


def create_app(config: AppConfig | None = None) -> Quart:
    """Create and configure the Quart application."""
    app = Quart(__name__)
    app_config = config or load_config()
    app.config.update(
        SECRET_KEY=app_config.secret_key,
        DATABASE_URL=app_config.database_url,
        TESTING=app_config.testing,
        SESSION_COOKIE_NAME=app_config.session_cookie_name,
        RSVP_SALT=app_config.rsvp_salt,
        REMINDER_SALT=app_config.reminder_salt,
    )
    init_db(app.config["DATABASE_URL"])

    app.register_blueprint(auth.bp)
    app.register_blueprint(admin.bp)
    app.register_blueprint(coach.bp)
    app.register_blueprint(rsvp.bp)

    @app.before_request
    async def open_session() -> None:
        factory = get_session_factory()
        g.db = factory()

    @app.after_request
    async def commit_session(response):  # type: ignore[no-untyped-def]
        if hasattr(g, "db"):
            if response.status_code < 400:
                await g.db.commit()
            else:
                await g.db.rollback()
            await g.db.close()
        return response

    @app.after_serving
    async def shutdown() -> None:
        await close_db()

    @app.context_processor
    def inject_csrf() -> dict[str, object]:
        return {"csrf_token": csrf_token}

    @app.get("/health")
    async def health():  # type: ignore[no-untyped-def]
        return jsonify({"status": "ok"}), 200

    @app.cli.command("init-db")
    def init_db_command() -> None:
        """Create database tables without Alembic for local tests."""
        asyncio.run(_create_tables())

    @app.cli.command("seed")
    def seed_command() -> None:
        """Seed an initial admin account."""
        asyncio.run(_seed_admin())

    @app.cli.command("reminders")
    def reminders_command() -> None:
        """Generate idempotent reminder notifications."""
        asyncio.run(_run_reminders())

    return app


async def _create_tables() -> None:
    if database.engine is None:
        raise RuntimeError("database engine is not initialized")
    async with database.engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)


async def _seed_admin() -> None:
    factory = get_session_factory()
    async with factory() as session:
        existing = await session.scalar(select(User).where(User.email == "admin@example.com"))
        if existing is None:
            session.add(
                User(
                    email="admin@example.com",
                    name="Admin User",
                    password_hash=hash_password("admin123"),
                    role=UserRole.ADMIN,
                    created_at=datetime.now(UTC),
                )
            )
        await session.commit()


async def _run_reminders() -> None:
    factory = get_session_factory()
    async with factory() as session:
        count = await generate_reminders(session)
        await session.commit()
        print(f"created {count} reminders")
