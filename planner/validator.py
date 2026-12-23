from planner.duty import is_duty_legal
from planner.search import NUMBER_OF_CREWS

REQUIRED_PLAN_KEYS = {"snapshot", "selected", "uncovered", "status"}


def validate_plan(plan, expected_snapshot, legs_by_id, proposals):
    problems = []

    # Set difference to find missing keys
    missing_keys = REQUIRED_PLAN_KEYS - plan.keys()
    if missing_keys:
        return [f"missing keys: {sorted(missing_keys)}"]

    if plan["snapshot"] != expected_snapshot:
        problems.append(f"snapshot is {plan['snapshot']!r}, expected {expected_snapshot!r}")

    selected_duty_ids = plan["selected"]

    # Hash set duplicate detection
    if len(set(selected_duty_ids)) != len(selected_duty_ids):
        problems.append("a duty is selected more than once")
    if len(selected_duty_ids) > NUMBER_OF_CREWS:
        problems.append(f"{len(selected_duty_ids)} duties selected for {NUMBER_OF_CREWS} crews")

    flown_leg_ids = []
    for duty_id in selected_duty_ids:
        if duty_id not in proposals:
            problems.append(f"unknown duty {duty_id}")
            continue
        duty_legs = [legs_by_id[leg_id] for leg_id in proposals[duty_id]]
        if not is_duty_legal(duty_legs):
            problems.append(f"duty {duty_id} is not legal in this timetable")
        flown_leg_ids.extend(proposals[duty_id])

    # Hash set duplicate detection
    if len(set(flown_leg_ids)) != len(flown_leg_ids):
        problems.append("a leg is flown by more than one selected duty")

    # Set difference to find legs nobody flies
    expected_uncovered_leg_ids = set(legs_by_id) - set(flown_leg_ids)
    if sorted(plan["uncovered"]) != sorted(expected_uncovered_leg_ids):
        problems.append(
            f"uncovered is {sorted(plan['uncovered'])}, expected {sorted(expected_uncovered_leg_ids)}"
        )

    expected_status = "PARTIAL" if expected_uncovered_leg_ids else "COMPLETE"
    if plan["status"] != expected_status:
        problems.append(f"status is {plan['status']!r}, expected {expected_status!r}")

    return problems