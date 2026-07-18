from pathlib import Path

import yaml


def test_docker_starts_hypercorn_with_asgi_app_object() -> None:
    dockerfile = Path("Dockerfile").read_text(encoding="utf-8")
    compose = Path("docker-compose.yml").read_text(encoding="utf-8")
    compose_config = yaml.safe_load(compose)

    assert "attendance_app.asgi:app" in dockerfile
    assert "attendance_app.asgi:app" in compose
    assert "hypercorn attendance_app.app:create_app" not in dockerfile
    assert "hypercorn attendance_app.app:create_app" not in compose
    assert "attendance_app.asgi:app" in compose_config["services"]["web"]["command"]
