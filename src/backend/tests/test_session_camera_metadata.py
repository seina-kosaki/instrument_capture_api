from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from fastapi.testclient import TestClient

from app.adapters.sqlite_store import SqliteMetadataStore
from app.config import Settings
from app.main import create_app


def test_session_start_requires_valid_camera_mount_type(client: TestClient) -> None:
    assert client.post("/sessions", json={}).status_code == 422
    assert (
        client.post(
            "/sessions", json={"camera_mount_type": "ceiling"}
        ).status_code
        == 422
    )


def test_session_camera_metadata_is_saved_and_returned(
    client: TestClient,
) -> None:
    response = client.post(
        "/sessions",
        json={"camera_model": "D455", "camera_mount_type": "fixed"},
    )

    assert response.status_code == 201
    session = response.json()
    expected_device = {
        "cameras": {"test_camera": {"device_id": "test-device-1"}}
    }
    assert session["camera_model"] == "D455"
    assert session["camera_mount_type"] == "fixed"
    assert session["camera_device"] == expected_device

    session_id = session["session_id"]
    assert client.get(f"/sessions/{session_id}").json()["camera_device"] == expected_device
    closed = client.post(f"/sessions/{session_id}/close").json()
    assert closed["camera_mount_type"] == "fixed"
    assert closed["camera_device"] == expected_device

    database_path = client.data_dir / "2026-10-05" / session_id / "metadata.sqlite3"
    with sqlite3.connect(database_path) as connection:
        camera_device_json, camera_mount_type = connection.execute(
            "SELECT camera_device_json, camera_mount_type FROM sessions WHERE session_id = ?",
            (session_id,),
        ).fetchone()
    assert camera_device_json == '{"cameras": {"test_camera": {"device_id": "test-device-1"}}}'
    assert camera_mount_type == "fixed"


def test_session_start_when_camera_id_yaml_is_missing_creates_no_session(
    tmp_path: Path, catalog_db: Path
) -> None:
    data_dir = tmp_path / "data"
    settings = Settings(
        data_dir=data_dir,
        catalog_db=catalog_db,
        camera_id_yaml=tmp_path / "missing-camera-id.yaml",
    )
    fixed = datetime(2026, 10, 5, 10, 0, tzinfo=ZoneInfo("Asia/Tokyo"))

    with TestClient(create_app(settings, clock=lambda: fixed)) as client:
        response = client.post(
            "/sessions", json={"camera_mount_type": "robot_hand_mounted"}
        )

    assert response.status_code == 400
    assert response.json()["code"] == "invalid_input"
    assert not list(data_dir.rglob("metadata.sqlite3"))


def test_session_start_requires_camera_name_when_yaml_has_multiple_cameras(
    tmp_path: Path, catalog_db: Path
) -> None:
    camera_id_yaml = tmp_path / "camera_id.yaml"
    camera_id_yaml.write_text(
        "cameras:\n  camera_a:\n    device_id: 'a'\n  camera_b:\n    device_id: 'b'\n",
        encoding="utf-8",
    )
    data_dir = tmp_path / "data"
    settings = Settings(
        data_dir=data_dir,
        catalog_db=catalog_db,
        camera_id_yaml=camera_id_yaml,
    )

    with TestClient(create_app(settings)) as client:
        response = client.post("/sessions", json={"camera_mount_type": "fixed"})

    assert response.status_code == 400
    assert not list(data_dir.rglob("metadata.sqlite3"))


def test_session_start_rejects_camera_config_without_device_id(
    tmp_path: Path, catalog_db: Path
) -> None:
    camera_id_yaml = tmp_path / "camera_id.yaml"
    camera_id_yaml.write_text(
        "cameras:\n  camera_a:\n    model: 'camera-model'\n",
        encoding="utf-8",
    )
    data_dir = tmp_path / "data"
    settings = Settings(
        data_dir=data_dir,
        catalog_db=catalog_db,
        camera_id_yaml=camera_id_yaml,
    )

    with TestClient(create_app(settings)) as client:
        response = client.post("/sessions", json={"camera_mount_type": "fixed"})

    assert response.status_code == 400
    assert not list(data_dir.rglob("metadata.sqlite3"))


def test_session_start_records_only_configured_camera(
    tmp_path: Path, catalog_db: Path
) -> None:
    camera_id_yaml = tmp_path / "camera_id.yaml"
    camera_id_yaml.write_text(
        "cameras:\n  camera_a:\n    device_id: 'a'\n  camera_b:\n    device_id: 'b'\n",
        encoding="utf-8",
    )
    settings = Settings(
        data_dir=tmp_path / "data",
        catalog_db=catalog_db,
        camera_id_yaml=camera_id_yaml,
        camera_name="camera_b",
    )

    with TestClient(create_app(settings)) as client:
        response = client.post(
            "/sessions", json={"camera_mount_type": "robot_hand_mounted"}
        )

    assert response.status_code == 201
    assert response.json()["camera_device"] == {
        "cameras": {"camera_b": {"device_id": "b"}}
    }


def test_legacy_sessions_receive_nullable_camera_columns(
    tmp_path: Path,
) -> None:
    database_path = tmp_path / "legacy.sqlite3"
    with sqlite3.connect(database_path) as connection:
        connection.execute(
            """CREATE TABLE sessions(
                session_id TEXT PRIMARY KEY, started_at TEXT NOT NULL, closed_at TEXT,
                operator TEXT, location TEXT, lighting TEXT, camera_model TEXT, notes TEXT
            )"""
        )
        connection.execute(
            "INSERT INTO sessions(session_id, started_at) VALUES (?, ?)",
            ("legacy-session", "2026-10-05T10:00:00+09:00"),
        )

    store = SqliteMetadataStore(database_path)
    session = store.get_session("legacy-session")

    assert session is not None
    assert session.camera_device is None
    assert session.camera_mount_type is None
    with sqlite3.connect(database_path) as connection:
        columns = {
            row[1]: row
            for row in connection.execute("PRAGMA table_info(sessions)")
        }
    for column in ("camera_device_json", "camera_mount_type"):
        assert columns[column][2] == "TEXT"
        assert columns[column][3] == 0
        assert columns[column][4] is None
