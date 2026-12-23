# Polaris Aviation: two-crew duty planner

Given a day of flights and a set of proposed duties, this tool chooses which
duties two crews should fly, then replans after each timetable update.

## Requirements

- Python 3.10 or newer
- pytest (only needed to run the tests)

## Setup

```
python -m venv .venv
.venv\Scripts\activate          # Windows PowerShell
source .venv/bin/activate       # macOS / Linux
pip install -r requirements.txt
```

## Run the planner

```
python -m planner.cli examples/example_input.json
```

The input is a JSON file with `legs`, `proposals` and `updates`. The output is
one plan for the base timetable, then one per update in order. Updates
accumulate.

```json
{
  "plans": [
    {"snapshot": "base", "selected": ["P1", "P4"], "uncovered": [], "status": "COMPLETE"},
    {"snapshot": "delay-L3", "selected": ["P2", "P4"], "uncovered": ["L3"], "status": "PARTIAL"}
  ]
}
```

When two plans tie on every rule, either is correct, so `delay-L3` may also
select `P3` and `P4` with `L1` uncovered.

## Run the tests

```
python -m pytest
```

## Project layout

| File | Purpose |
|---|---|
| `planner/duty.py` | `Leg` type, duty legality rules, waiting time |
| `planner/search.py` | filters legal duties and chooses the best combination |
| `planner/validator.py` | `validate_plan`, a separately callable plan checker |
| `planner/cli.py` | reads the JSON, replays updates, validates and prints each plan |
| `tests/test_planner.py` | boundary, selection, replanning and validator tests |
| `examples/example_input.json` | the example from the assignment |
| `examples/my_example.json` | my own example where one delay changes the chosen duties |
| `DECISIONS.md` | written answers on the design |

## Rules implemented

- A duty is legal when consecutive legs meet at the same station, each
  connection is at least 15 minutes, and the span from first departure to
  final arrival is at most 90 minutes (this includes single-leg duties).
- Two crews, each flying at most one duty, and no leg appears twice.
- Plans are ranked by most legs covered, then fewest crews, then least waiting
  time between legs within duties.

## Validator

`planner.validator.validate_plan(plan, expected_snapshot, legs_by_id, proposals)`
returns a list of problems. An empty list means the plan is accepted. It checks
feasibility and reporting only, not whether a better plan exists. The planner
runs it on every plan before returning.