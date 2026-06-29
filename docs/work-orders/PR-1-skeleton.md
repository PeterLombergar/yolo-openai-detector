# Work Order — PR-1: Project Skeleton + Constitution Wiring

> This is a bounded, PR-sized task for the execution agent. Do exactly this, then
> report in the format required by `AGENTS.md` §9. Do not implement detection,
> auth logic, validation, or decoding yet — those are later PRs.

## Current verified project state

The repository contains governance and design artifacts (`AGENTS.md`,
`CLAUDE.md`, `README.md`, `docs/*`) and an empty source/test directory skeleton.
There is no running application yet.

## Task goal

Stand up a minimal, runnable FastAPI application skeleton with a health endpoint
and a passing CI test, establishing the package layout the later PRs fill in.

## Acceptance criteria (domain language)

- The app boots with `uvicorn` and serves `GET /healthz` returning `200` with a
  small JSON body (e.g. `{"status": "ok"}`).
- The package `cpu_yolo_openai` is importable; the module folders from the
  architecture (`api`, `auth`, `detector`, `schemas`, `imaging`) exist as real
  Python packages (with `__init__.py`).
- A `pytest` test verifies the health endpoint returns `200`.
- CI runs the test suite on CPU and passes.
- `requirements.txt` / `pyproject.toml` declare only what this PR needs
  (FastAPI, Uvicorn, pytest, httpx). Do **not** add Ultralytics, Pillow, etc.
  yet — they arrive in the PRs that use them.

## Files / areas to inspect

- `AGENTS.md` (all of it), `docs/architecture.md` (§3 layering), `README.md`
  (repository layout).

## Constraints and non-goals (for this PR)

- No detection, auth, validation, decoding, or `/v1/chat/completions` route yet.
- Do not import any inference library.
- Do not add dependencies beyond those listed above.
- Respect the module boundaries in `AGENTS.md` §3 — create the package folders,
  leave them empty (or with a docstring `__init__.py`).

## Required implementation behavior

- Create `src/cpu_yolo_openai/__init__.py` and `__init__.py` in each submodule.
- Create the FastAPI app (e.g. `src/cpu_yolo_openai/api/app.py`) exposing
  `GET /healthz`.
- Provide a run entry point documented in the README update (how to launch with
  uvicorn).

## Tests to add

- `tests/test_healthz.py`: assert `GET /healthz` → `200` and expected JSON.

## Tools / dependencies the agent may install in the VM

- `fastapi`, `uvicorn[standard]`, `pytest`, `httpx`. Declare them in the
  dependency manifest.

## Documentation updates

- Update the README "Status" section if the run instructions change.

## Branch and PR instructions

- Branch: `pr-1-skeleton`.
- One coherent PR. Do not touch `docs/` design files except a minor README note.
- Do not merge your own PR.

## Final report

- Use the report format in `AGENTS.md` §9 exactly.
