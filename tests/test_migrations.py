from pathlib import Path


def test_initial_migration_uses_str_enum_values() -> None:
    migration = Path("migrations/versions/0001_initial.py").read_text(encoding="utf-8")

    assert '"admin", "coach"' in migration
    assert '"present", "absent", "excused"' in migration
    assert '"pending", "yes", "no", "maybe"' in migration
    assert '"invitation", "reminder"' in migration
