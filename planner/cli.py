import argparse
import json
from dataclasses import replace

from planner.duty import Leg
from planner.search import find_legal_duties, choose_best_duties
from planner.validator import validate_plan


def plan_all_snapshots(input_data):
    legs_by_id = {leg["id"]: Leg(**leg) for leg in input_data["legs"]}
    proposals = input_data["proposals"]
    updates = input_data["updates"]

    # Sequential replay: each update is applied on top of the previous state
    timeline = [("base", None)] + [(update["name"], update) for update in updates]

    plans = []
    for snapshot_name, update in timeline:
        if update is not None:
            legs_by_id[update["leg"]] = replace(
                legs_by_id[update["leg"]],
                depart=update["depart"],
                arrive=update["arrive"],
            )

        legal_duties = find_legal_duties(legs_by_id, proposals)
        selected_duty_ids = choose_best_duties(legal_duties)

        # Set difference: legs that no selected duty flies
        flown_leg_ids = {
            leg_id for duty_id in selected_duty_ids for leg_id in proposals[duty_id]
        }
        uncovered_leg_ids = [leg_id for leg_id in legs_by_id if leg_id not in flown_leg_ids]

        plan = {
            "snapshot": snapshot_name,
            "selected": selected_duty_ids,
            "uncovered": uncovered_leg_ids,
            "status": "PARTIAL" if uncovered_leg_ids else "COMPLETE",
        }

        problems = validate_plan(plan, snapshot_name, legs_by_id, proposals)
        if problems:
            raise ValueError(f"plan for {snapshot_name} failed validation: {problems}")
        plans.append(plan)

    return {"plans": plans}


def main():
    argument_parser = argparse.ArgumentParser(description="Plan two crews across a day of flights.")
    argument_parser.add_argument("input_file", help="path to the JSON input file")
    arguments = argument_parser.parse_args()

    with open(arguments.input_file) as input_file:
        input_data = json.load(input_file)

    print(json.dumps(plan_all_snapshots(input_data), indent=2))


if __name__ == "__main__":
    main()