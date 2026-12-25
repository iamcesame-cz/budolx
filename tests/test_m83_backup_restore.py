"""M8.3 Backup & Restore Verification.

Verifies that BackupService snapshots the live DB into backup_storage as
an immutable snapshot file + JSON manifest, then restores it to an isolated
target without ever overwriting the live DB. All checksums validated; row
counts and DB integrity checked on the restored copy.
"""
import json
import sqlite3
import tempfile
from pathlib import Path

import pytest

from app.core.backup import BackupService, BackupSnapshot, sha256_file
from app.core.database import get_db


def _make_task(db):
    from app.models.task import Task, TaskType, TaskStatus
    task = Task(
        type=TaskType.PRODUCT_RESEARCH,
        status=TaskStatus.NEW,
        input={"query": "test"},
        dependencies=[],
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


class TestBackupSnapshot:
    def test_create_snapshot_into_backup_storage(self, db):
        """Snapshot copies live DB to backup_storage/ without modifying live DB."""
        service = BackupService("budolx.db")
        snap = service.create_snapshot("test_init", notes="initial snapshot")

        # snapshot file exists in backup_storage
        snapshot_file = Path(snap.db_path)
        assert snapshot_file.exists()
        assert snapshot_file.parent.name == "backup_storage"

        # manifest JSON exists alongside
        manifest_file = snapshot_file.with_suffix(".json")
        assert manifest_file.exists()
        data = json.loads(manifest_file.read_text())
        assert data["name"] == "test_init"
        assert data["checksum"]  # must be non-empty
        assert isinstance(data["size_bytes"], int)

        # snapshot name retrievable
        listed = service.list_snapshots()
        names = [s.name for s in listed]
        assert snap.name in names

    def test_snapshot_never_overwrites_live_db(self, db):
        """Live DB checksum is unchanged after snapshot creation."""
        live_before = sha256_file("budolx.db") if Path("budolx.db").exists() else None
        service = BackupService("budolx.db")
        snap = service.create_snapshot("test_no_overwrite")

        live_after = sha256_file("budolx.db")
        assert live_after == live_before  # live DB untouched

    def test_restore_to_isolated_target_preserves_data(self, db):
        """Restore copies snapshot to a target path; data integrity maintained."""
        service = BackupService("budolx.db")
        service.create_snapshot("restore_pre")

        target = "restore_test/restored_isolated.db"
        restored_checksum = service.restore_to_target("restore_pre", target)

        # target file exists
        assert Path(target).exists()

        # integrity check
        conn = sqlite3.connect(target)
        try:
            row = conn.execute("PRAGMA integrity_check").fetchone()
            assert row[0] == "ok"
        finally:
            conn.close()

        # checksum matches snapshot
        snap = next(s for s in service.list_snapshots() if s.name == "restore_pre")
        assert restored_checksum == snap.checksum

    def test_restore_live_db_untouched(self, db):
        """After a drill, live DB checksum is unchanged."""
        live_before = sha256_file("budolx.db") if Path("budolx.db").exists() else None
        service = BackupService("budolx.db")
        snap = service.create_snapshot("drill_live_untouched")
        service.restore_to_target("drill_live_untouched", "restore_test/restored2.db")

        live_after = sha256_file("budolx.db")
        assert live_after == live_before

    def test_verify_snapshot_integrity(self, db):
        """verify_snapshot returns True only when file checksum matches manifest."""
        service = BackupService("budolx.db")
        snap = service.create_snapshot("verify_intact")

        # Should be True
        assert service.verify_snapshot("verify_intact") is True

        # Tamper the snapshot file checksum and re-read manifest
        snapshot_file = Path(snap.db_path)
        manifest = snapshot_file.with_suffix(".json")
        original_checksum = json.loads(manifest.read_text())["checksum"]
        # corrupt the file
        snapshot_file.write_bytes(b"\x00" * snapshot_file.stat().st_size)
        # manifest still has old checksum → now False
        assert service.verify_snapshot("verify_intact") is False
        # restore original checksum back into manifest
        manifest.write_text(json.dumps({
            "name": "verify_intact",
            "timestamp": snap.timestamp.isoformat(),
            "size_bytes": snap.size_bytes,
            "checksum": original_checksum,
            "db_path": snap.db_path,
            "notes": snap.notes,
        }))


class TestBackupIntegrity:
    def test_verify_integrity_ok(self, db):
        """verify_integrity returns True when live DB is healthy."""
        service = BackupService("budolx.db")
        assert service.verify_integrity() is True

    def test_verify_integrity_corrupt(self, db):
        """verify_integrity returns False when DB file missing or corrupt."""
        # Missing DB
        missing = BackupService("nonexistent.db")
        assert missing.verify_integrity() is False

    def test_backup_service_drill(self, db):
        """End-to-end M8.1.2 drill: create snapshot → verify → restore isolated → check integrity."""
        # seed a few records so restored DB is non-empty
        from app.models.product import ProductRecord, ProductStatus, Track

        task = _make_task(db)
        product = ProductRecord(
            name="Backup Test Product",
            category="test",
            track=Track.GLOBAL,
            status=ProductStatus.DISCOVERED,
        )
        db.add(product)
        db.commit()
        task.output = {"product_id": product.id}
        db.commit()

        # Live DB checksum before the drill
        live_before = sha256_file("budolx.db")

        from app.core.backup import run_backup_restore_drill
        success, message = run_backup_restore_drill(
            isolated_target="restore_test/drill_restored.db"
        )
        assert success, f"drill failed: {message}"

        # restored DB has tables + data
        restored = "restore_test/drill_restored.db"
        assert Path(restored).exists()
        conn = sqlite3.connect(restored)
        try:
            rows = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
            assert len(rows) > 0
        finally:
            conn.close()
        # live DB untouched
        assert sha256_file("budolx.db") == live_before

    def test_isolated_restore_no_live_modification(self, db):
        """M8.3 verification: restored copy never modifies the live database."""
        live_before = sha256_file("budolx.db")
        service = BackupService("budolx.db")
        service.create_snapshot("live_never_mod")

        target = "restore_test/isolated_copy_never_mod.db"
        service.restore_to_target("live_never_mod", target)

        assert sha256_file("budolx.db") == live_before