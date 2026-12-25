# BUDOLX

BUDOLX — AI-powered affiliate media platform. Smart Finds. Better Choices.

Faceless affiliate media business with two tracks under one brand: **BUDOLX Global**
(English) and **BUDOLX PH** (Taglish). Built incrementally with Owner approval gates.

> **Status:** M4 (AI workforce) is **NOT authorized** — architecture review only.
> Nothing in this repository authorizes coding, installs, spending, or deployment.
> See `docs/17-m4-architecture-review.md` for the M4 review record.

## Layout

- `app/` — application code (deterministic core, memory, API).
- `tests/` — pytest suite.
- `alembic/`, `alembic.ini` — database migrations.
- `docs/` — version-controlled planning and decision documents.

## Requirements

- Python >= 3.12

## Install

```
pip install .
```

Development tooling (optional):

```
pip install -e ".[dev]"
```

## Test

```
pytest
```

## Documentation

The authoritative planning, decision, and security records live in `docs/`. Start with
`docs/16-implementation-roadmap.md` (milestones M0–M8) and
`docs/01-approved-decisions-register.md` (approved-decision log).
