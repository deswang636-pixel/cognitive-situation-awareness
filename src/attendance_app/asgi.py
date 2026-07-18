"""ASGI entry point for Hypercorn."""

from attendance_app.app import create_app

app = create_app()
