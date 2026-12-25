# BUDOLX — M8.5: SQLite → PostgreSQL Migration Plan

Version: 0.1 | Date: 2026-12-26
Status: **PLANNING ONLY — no migration executed.** This document is a design + compatibility checklist. SQLite remains the dev + staging database until the Owner separately authorizes migration work.

**Owner authorization boundary (verbatim from the M8 instructions):**
> Do not install psycopg2, migrate the database, run production-style concurrency testing, or provision hosting without separate Owner approval.

Accordingly: no driver installed, no database migrated, no concurrency tests run, no hosting provisioned as part of M8.5. Every item below is a plan, not a completed act.

---

## 1. Why PostgreSQL for production

SQLite is perfect for dev and current staging: zero-config, file-based, and the entire test suite (271 tests) runs against it in seconds. The blueprint (§5.2) calls for PostgreSQL in production for one reason: **multi-agent concurrency**. Multiple agent roles writing simultaneously need real row-level locking and connection pooling that SQLite's single-writer model cannot provide.

The decision point is Owner-decided at production approval time: if BUDOLX production runs a single-process orchestrator with modest write volume, SQLite may remain viable; if multi-writer agent concurrency is needed, PostgreSQL is required.

## 2. Migration design (planned phases)

### Phase A — Driver + connection layer (Owner gate required)
1. Add `psycopg2-binary` to dependencies **after Owner approval**.
2. `app/core/database.py` `get_engine()` already branches on `database_url.startswith("sqlite")` — the PostgreSQL branch needs:
   - `pool_size` / `max_overflow` tuning
   - No `check_same_thread` arg (already correctly excluded)
   - No PRAGMA listener (already correctly excluded)
3. `DATABASE_URL` env var switch in `.env.example` with commented PostgreSQL example.
4. Verify `get_settings()` reads PostgreSQL URLs identically (Pydantic settings — no code change expected).

### Phase B — Schema migration via Alembic
The plan: generate a **new migration** against a PostgreSQL target, **not** convert the SQLite migrations. Rationale: SQLite migrations contain SQLite-specific `sa.Enum(...)` type implementations and are already stamped (`a1f2c3d4e5b6` on the live DB). Cleanest path:
1. Point `alembic.ini` / `env.py` at a fresh empty PostgreSQL database.
2. `alembic upgrade head` from scratch on PostgreSQL (initial schema + all subsequent revisions) — this validates every revision chain is PostgreSQL-compatible.
3. Data migration: per-table ETL from SQLite to PostgreSQL with an idempotent, checksummed copy script (row counts + per-table SHA-256 of serialized rows compared before/after).
4. Freeze writes on SQLite, final diff copy, flip `DATABASE_URL`, verify app start + full test suite green on PostgreSQL.
5. Keep the SQLite DB as a read-only archive for the 2-year audit retention window.

### Phase C — Production-style concurrency check (blueprint §5.2)
1. Multi-session concurrent write test: two+ sessions writing different rows of the same table simultaneously (SQLite would serialize/block; PostgreSQL must not).
2. Row-lock behavior under the approval engine (two owners deciding different approvals concurrently).
3. Long-running transaction + concurrent audit writes (audit must never block on business writes beyond a bound).
4. Pool exhaustion behavior (connection pool max reached → graceful queueing, not crash).
5. Deadlock detection and retry: the approval engine and execution boundary have no deadlock retry logic today; PostgreSQL adds real deadlock potential. **Design note:** add a small retry wrapper around approval/audit writes before production.

### Phase D — Backup tooling adaptation
`app/core/backup.py` is SQLite-specific (`shutil.copy2` of a DB file, `sqlite3.connect` integrity checks). PostgreSQL backup plan:
1. Replace file-copy snapshots with `pg_dump` (or WAL archiving once a production host exists).
2. Keep the same manifest + SHA-256 checksum pattern (checksum the dump file).
3. Restore drill: `pg_restore` into a scratch database, same integrity/row-count checks, same "never overwrite live DB" rule.
4. `PRAGMA integrity_check` equivalent: `pg_amcheck` or per-table `COUNT(*)` + checksum comparisons.

## 3. Compatibility checklist (verified against the codebase 2026-12-26)

### ✅ Already PostgreSQL-compatible (no changes needed)

| Item | Where | Notes |
|---|---|---|
| Engine URL branching | `app/core/database.py` | Correctly guards `check_same_thread` and PRAGMA listener to SQLite-only |
| ORM models | `app/models/*` | Pure SQLAlchemy 2.0 typed mappings; dialect-agnostic |
| `JSON` columns | 60 columns across 9 model files | SQLAlchemy `JSON` type renders as `JSONB`-compatible `json` type on PostgreSQL (renders as `JSON` by default; consider `JSONB` for indexing — decision below) |
| `Enum` columns | task, product, approval, user (8 Enum types) | SQLAlchemy `Enum` with native enum creation; PostgreSQL supports native `CREATE TYPE` — a deliberate compile-time decision needed |
| `Numeric(5,2)` | `product_records.commission_rate` | Portable |
| Alembic revision chain | `alembic/versions/` (3 revisions) | All standard `op.create_table`; nothing SQLite-specific in the migration code itself |
| Session/transaction patterns | `app/core/database.py` | Standard sessionmaker; no SQLite-only idioms |

### ⚠️ Decisions needed before migration

| # | Decision | Options | Recommendation |
|---|---|---|---|
| D1 | JSON column type | `sa.JSON` (PostgreSQL `json`) vs `sa.JSONB` (binary, indexable) | **JSONB** — evidence_refs and metadata are queried/filtered in validation windows and approvals |
| D2 | Native enum vs varchar+check | `sa.Enum(native_enum=True)` (CREATE TYPE) vs `native_enum=False` (varchar + CHECK constraint) | **native_enum=False** — avoids the pain of ALTER TYPE on enum value changes (already bitten by enum churn in M8.2 work); simpler Alembic story |
| D3 | Case-sensitivity of search/lookups | SQLite is case-insensitive by default for ASCII; PostgreSQL is case-sensitive | Audit trail lookups by actor/target in `AuditService.get_audit_trail` use exact match — verify no case-sensitive regression in M8.2-style audit queries |
| D3b | String length semantics | SQLite ignores `String(200)` limits; PostgreSQL enforces `varchar(n)`. Existing data may exceed limits. | Pre-migration data scan: max length per string column vs declared limit; widen columns that fail before cutover |
| D4 | Transaction isolation | SQLite default = serializable-ish per-file; PostgreSQL default = read committed | Approval engine's "check-then-decide" (read approval status then write decision) needs `SELECT ... FOR UPDATE` or an optimistic guard to prevent double-decide races under concurrency |
| D4b | ID sequence behavior | SQLite rowid vs PostgreSQL sequences | None — `autoincrement=True` maps to `SERIAL`/IDENTITY cleanly |
| D5 | Backup integration | See Phase D above | Design in M8.5, implement only after hosting exists |

### 🚫 Known blockers to resolve **before** attempting migration

| # | Blocker | Why it blocks | Fix (planned, not done) |
|---|---|---|---**|
| B1 | `metadata` column name | SQLAlchemy reserves `metadata` for `Base.metadata`; currently emits SAWarning on import. On PostgreSQL this remains a warning, but the rename is overdue (M7 follow-up) — do the rename **before** the migration to avoid migrating a name we intend to change | Rename `metadata` → `meta` (or `extra`) in models + one Alembic revision; 60 columns across 9 files |
| B2 | Enum value-case churn | `ProductStatus` has lowercase *values* (`"discovered"`) but the DB column stores UPPERCASE names (`DISCOVERED`) via the state machine; `EscalationStatus` round-trips as UPPERCASE strings | Unify one canonical enum representation before migration; add regression tests on round-trip values |
| B3 | `datetime.utcnow()` deprecation | 20+ call sites emit DeprecationWarning on every test run; PostgreSQL `TIMESTAMP WITHOUT TIME ZONE` + naive UTC datetimes is a known footgun (naive vs aware mismatches) | Switch all to `datetime.now(timezone.utc)` + `DateTime(timezone=True)` **before** migration so PostgreSQL gets `timestamptz` from day one |
| B4 | Dual `TaskStatus` enum classes | `app.models.task.TaskStatus` vs `app.core.state_machine.TaskStatus` are distinct classes with the same name; cross-class comparisons are always False (caused the M8.2 `resolve_hold` bug) | Unify into one enum module imported everywhere (root cause fix, already partially worked around) |
| B5 | Backup service is SQLite-only | `backup.py` file-copy + `sqlite3` module would silently misbehave if `database_url` is PostgreSQL | Phase D redesign; until then, keep `backup.py` failing-closed on non-SQLite URLs (small guard to add) |

## 4. Migration execution checklist (for the future Owner-authorized run)

Pre-flight (all must pass before cutover):
- [ ] Owner approval recorded (Tier-5 financial gate — hosting + driver install)
- [ ] B1–B4 blockers resolved, full suite green on SQLite
- [ ] Pre-migration snapshot (`backup_storage/`, checksummed, manifest)
- [ ] Fresh PostgreSQL instance reachable; `DATABASE_URL` set
- [ ] `alembic upgrade head` succeeds on empty PostgreSQL
- [ ] Data ETL script: row counts per table match; per-table content checksums match
- [ ] Full test suite green against PostgreSQL (the M8 roadmap acceptance criterion: "same test suite green on both")
- [ ] Concurrency checks (Phase C) executed and passing
- [ ] Backup/restore drill on PostgreSQL passes
- [ ] SQLite DB preserved read-only for audit retention

Rollback plan: SQLite snapshot is untouched throughout (restore-never-overwrites rule); rollback = flip `DATABASE_URL` back to SQLite and re-verify. ETL is additive only — PostgreSQL side can be dropped and rebuilt from SQLite at any point before cutover.

## 5. What this document does NOT authorize

- Installing psycopg2 or any PostgreSQL driver
- Creating a PostgreSQL database (local or hosted)
- Running the migration or ETL
- Provisioning any hosting
- Any spend whatsoever

All of the above require separate, explicit Owner approval per the M8 instructions and blueprint §9.

---

**END M8.5 MIGRATION PLAN v0.1**