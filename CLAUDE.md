# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

PR-Tracker is a powerlifting training tracker focused on recommending when a lifter should attempt
a PR ("peak week"). It models training sessions (squat/bench/deadlift) as sets with weight/reps and a
simple grinder flag (RPE is intentionally not used — this lifter's coach doesn't program by RPE), and
pushes the recommended peak week later than originally planned when the lifter stalls on progression
or grinds through sets.

## Environment

- Python 3.14, virtual env in `venv/` (created via `python -m venv venv`).
- Test framework: `pytest` (installed in the venv; no `requirements.txt` yet — dependencies are
  currently just pytest itself).
- Run commands via the venv's Python directly if it isn't activated, e.g.
  `venv/Scripts/python -m pytest` (Windows) instead of relying on a global `python`/`pytest`.

## Common commands

- Run all tests: `pytest`
- Run a single test file: `pytest tests/test_peak_logic.py`
- Run a single test: `pytest tests/test_peak_logic.py::test_name`

## Architecture

The project is organized into layers, most of which are currently stubs (`storage/`, `interfaces/`
are empty `__init__.py` placeholders for future persistence and UI/CLI layers):

- `core/models.py` — data model layer.
  - `WeightUnit` / `LiftType` enums.
  - `SetEntry`: one set (weight, unit, reps, `was_grinder`). Handles kg/lb conversion so downstream
    logic can always work in a single unit (`weight_in_kg()`).
  - `Session`: one training session (date, lift type, list of `SetEntry`). Provides `top_set()`
    (heaviest set by kg) and `had_a_grinder()` (whether any set that session was flagged as a grind).
- `core/peak_logic.py` — the peak-week recommendation algorithm. Consumes `Session`/`SetEntry` from
  `core/models.py`. Key pieces:
  - Tunable constants at the top of the file (`WEEKS_WITHOUT_PROGRESS_WARNING`,
    `DELAY_WEEKS_PER_STALL`, `DELAY_WEEKS_PER_GRINDER`) — these encode the coaching rules-of-thumb the
    model is built around and are expected to be adjusted as the model is refined.
  - `weeks_since_last_progress(sessions)`: counts consecutive sessions (assumed sorted oldest→newest)
    since the lifter's top set (by kg) last increased.
  - `recommend_peak_week(sessions)`: adds `DELAY_WEEKS_PER_GRINDER` for every session where
    `had_a_grinder()` is true, adds `DELAY_WEEKS_PER_STALL` if `weeks_since_last_progress` meets
    `WEEKS_WITHOUT_PROGRESS_WARNING`, and adds the result to the original planned peak week (week 4).

When changing the model, the constants and the two independent signals (grinder sessions vs.
progression-stall warning) are the load-bearing pieces — they're designed to be tuned separately.
