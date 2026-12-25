# BUDOLX — M8.4: Backup & Recovery Documentation

Version: 0.1 | Date: 2026-12-26
Status: DRAFT — pending Owner acceptance as part of M8 closeout.
Scope: dev + staging (SQLite). Production PostgreSQL backup tooling is designed in M8.5 but **not** implemented — production deployment is a separate Owner gate.

---

## 1. What is implemented today (verified 2026-12-26)

| Capability | Status | Evidence |
|---|---|---|
| Snapshot creation (live DB → `backup_storage/` immutable copy) | ✅ Implemented | `app/core/backup.py` `BackupService.create_snapshot` |
| SHA-256 checksum recorded in JSON manifest per snapshot | ✅ Implemented | manifest written next to each `.db` snapshot |
| Checksum re-verification (manifest vs file bytes) | ✅ Implemented | `BackupService.verify_snapshot` |
| Isolated restore to a fresh target path | ✅ Implemented | `BackupService.restore_to_target` — **never** writes over the live DB |
| Restored-copy integrity (`PRAGMA integrity_check`) + table/row-count checks | ✅ Implemented | `run_backup_restore_drill` |
| Live-DB-untouched guarantee (checksum before/after drill) | ✅ Implemented | drill step 5; also asserted in tests |
| Automated tests for all of the above | ✅ Implemented | `tests/test_m83_backup_restore.py` (9 tests) |
| Real drill on the live `budolx.db` | ✅ Executed 2026-12-26 | `backup_evidence.log` |

**Not implemented (planned, needs Owner approval before production):**
- Scheduled daily backups (no scheduler exists yet — snapshots are manual/triggered)
- Daily incremental diffs (`.zip` archives)
- Automated retention cleanup (retention enforcement is policy, not code, today)
- Off-site/remote backup storage (snapshots live on the same disk as the live DB — a single-disk failure destroys both)
- Continuous restore verification in a running staging instance

These gaps are carried into M8.5 planning and the production-readiness checklist.

---

## 2. Backup frequency & retention policy (policy — enforcement pending implementation)

| Tier | Frequency | Retention | Format |
|---|---|---|---|
| Operational snapshots | Daily (once automated) | 1 year (365 days) | Full SQLite copy per snapshot; incremental diffs once implemented |
| Audit snapshots | On milestone closeout + before any migration/restore drill | 2 years (730 days) | Full SQLite copy, immutable |
| Pre-migration snapshot | Before every schema migration | 2 years | Full SQLite copy |

Rules:
- No backup is ever deleted automatically while this doc says "pending implementation"; cleanup is a manual, Owner-visible act.
- Retention policy changes require Owner approval (same gate class as deployment).
- Every snapshot has a JSON manifest (name, UTC timestamp, size, SHA-256, notes). A snapshot without a manifest is treated as invalid and must not be restored from.

---

## 3. Checksum verification procedure

1. **At creation:** `create_snapshot` computes SHA-256 of the snapshot file and writes it to the manifest.
2. **Before restore:** `restore_to_target` recomputes the snapshot's SHA-256 and compares against the manifest. Mismatch → `BackupError`, restore aborts.
3. **After restore:** the restored target's SHA-256 is recomputed and compared to the snapshot manifest. Mismatch → the restored copy is deleted and an error raised.
4. **Live DB safety:** the drill records the live DB checksum before and after; they must be identical, or the drill fails.

## 4. Restore procedure (isolated restore — the only supported mode)

**Hard rule: restores never overwrite the live database.** `restore_from_snapshot` (in-place overwrite) from the original M8 draft was **removed**; only `restore_to_target` exists.

1. Pick the snapshot from `backup_storage/` (verify its manifest exists).
2. Verify the snapshot checksum (step 3 above).
3. Restore to a **fresh isolated path** (e.g. `restore_test/<name>.db`), never `budolx.db`.
4. Run `PRAGMA integrity_check` on the restored copy — must return `ok`.
5. Compare table list and row counts against expected values.
6. Point a **staging** instance (separate `DATABASE_URL`) at the restored copy for verification. The dev/staging instance's normal app start + read/write ops are the acceptance test.
7. Record the drill in the evidence log (`backup_evidence.log`) and in the audit trail.

To actually promote a restored copy to become the working DB (disaster recovery), the Owner must explicitly authorize it; the promotion is a deliberate copy with a pre-promotion audit entry, not part of the drill.

## 5. Recovery responsibilities

| Actor | Responsibility |
|---|---|
| Owner (Sam) | Approves retention policy changes; authorizes any disaster-recovery promotion of a restored copy over the working DB; reviews drill evidence at each milestone closeout |
| Platform (via orchestration/agent) | Executes snapshots and drills; writes manifests and evidence logs; records audit entries; never performs in-place restore without explicit Owner authorization |
| Reviewer role (in-app QA) | Independent verification of drill evidence when M8 artifacts are reviewed |

## 6. Scheduled recovery exercises

- **Milestone-closeout drill:** a full isolated backup-restore drill (as run 2026-12-26, evidence in `backup_evidence.log`) is required before each milestone closeout and before any database migration.
- **Quarterly drill (production policy):** once staging is running continuously, a quarterly drill verifies backup + restore + app-start on the restored copy. **Not yet scheduled** — activates with production approval.
- **Ad-hoc:** Owner-initiated at any time; same procedure and evidence requirements.

## 7. Failure modes

| Failure | Detection | Mitigation |
|---|---|---|
| Corrupted snapshot | SHA-256 mismatch at verify time | Snapshot rejected; use next-oldest snapshot |
| Restored copy differs from snapshot | Post-restore checksum mismatch | Restored copy deleted automatically; drill fails loudly |
| Live DB accidentally modified by a drill | Before/after live checksums in drill | Drill fails; drill code only ever reads the live DB (no write path exists in `BackupService`) |
| Backup storage on same disk as live DB | Known limitation (see §1) | Off-site storage is a production prerequisite — M8.5 checklist item |

## 8. Evidence for M8.4 acceptance

1. `backup_evidence.log` — real drill 2026-12-26: snapshot checksum `22db669f…d06ca60`, restored copy checksum identical, live DB unchanged, `integrity_check: ok`, 14 tables restored.
2. `tests/test_m83_backup_restore.py` — 9/9 passing (snapshot, checksum, isolated restore, live-untouched, corruption detection).
3. Full suite 271/271 passing at time of writing.
4. This document.