import pytest

import main


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DB_PATH", str(tmp_path / "test.db"))
    main.init_db()
    with main.get_conn() as conn:
        conn.executemany(
            "INSERT INTO cases (title, client, notes) VALUES (?, ?, ?)",
            [
                ("Smith v. Jones", "Smith", "contract dispute"),
                ("Lease review", "ABC Corp", "commercial lease renewal"),
            ],
        )