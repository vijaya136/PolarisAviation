from planner.duty import Leg, is_duty_legal, calculate_total_waiting_minutes
from planner.search import find_legal_duties, choose_best_duties
import pytest
from dataclasses import replace
from planner.validator import validate_plan
import json
from planner.cli import plan_all_snapshots

def test_gap_of_exactly_15_is_legal():
    first = Leg("A", "X", "Y", 0, 20)
    second = Leg("B", "Y", "Z", 35, 50)
    assert is_duty_legal([first, second])


def test_gap_of_14_is_illegal():
    first = Leg("A", "X", "Y", 0, 20)
    second = Leg("B", "Y", "Z", 34, 50)
    assert not is_duty_legal([first, second])


def test_span_of_exactly_90_is_legal():
    first = Leg("A", "X", "Y", 0, 20)
    second = Leg("B", "Y", "Z", 35, 90)
    assert is_duty_legal([first, second])


def test_span_of_91_is_illegal():
    first = Leg("A", "X", "Y", 0, 20)
    second = Leg("B", "Y", "Z", 35, 91)
    assert not is_duty_legal([first, second])


def test_single_leg_over_90_is_illegal():
    assert not is_duty_legal([Leg("A", "X", "Y", 0, 91)])


def test_station_mismatch_is_illegal():
    first = Leg("A", "X", "Y", 0, 20)
    second = Leg("B", "Q", "Z", 40, 50)
    assert not is_duty_legal([first, second])


def test_waiting_time_sums_the_gaps():
    first = Leg("A", "X", "Y", 0, 20)
    second = Leg("B", "Y", "Z", 35, 50)
    third = Leg("C", "Z", "W", 70, 80)
    assert calculate_total_waiting_minutes([first, second, third]) == 35

def test_example_base_timetable_covers_every_leg():
    legs_by_id = {leg.id: leg for leg in [
        Leg("L1", "A", "B", 0, 20),
        Leg("L2", "B", "C", 35, 55),
        Leg("L3", "C", "D", 70, 90),
        Leg("L4", "X", "Y", 8, 30),
        Leg("L5", "Y", "Z", 45, 65),
    ]}
    proposals = {
        "P1": ["L1", "L2", "L3"],
        "P2": ["L1", "L2"],
        "P3": ["L2", "L3"],
        "P4": ["L4", "L5"],
    }
    legal_duties = find_legal_duties(legs_by_id, proposals)
    assert set(choose_best_duties(legal_duties)) == {"P1", "P4"}


def test_duty_becomes_unusable_after_delay():
    legs_by_id = {leg.id: leg for leg in [
        Leg("L1", "A", "B", 0, 20),
        Leg("L2", "B", "C", 35, 55),
        Leg("L3", "C", "D", 70, 95),
        Leg("L4", "X", "Y", 8, 30),
        Leg("L5", "Y", "Z", 45, 65),
    ]}
    proposals = {
        "P1": ["L1", "L2", "L3"],
        "P2": ["L1", "L2"],
        "P3": ["L2", "L3"],
        "P4": ["L4", "L5"],
    }
    legal_duties = find_legal_duties(legs_by_id, proposals)
    assert "P1" not in legal_duties
    assert set(choose_best_duties(legal_duties)) in ({"P2", "P4"}, {"P3", "P4"})


def test_longest_duty_first_would_lose_coverage():
    legs_by_id = {leg.id: leg for leg in [
        Leg("L1", "A", "B", 0, 20),
        Leg("L2", "B", "C", 35, 55),
        Leg("L3", "C", "D", 70, 90),
        Leg("L4", "D", "E", 105, 120),
        Leg("L5", "E", "F", 135, 150),
    ]}
    proposals = {
        "LONGEST": ["L2", "L3", "L4"],
        "FIRST_HALF": ["L1", "L2"],
        "SECOND_HALF": ["L4", "L5"],
    }
    legal_duties = find_legal_duties(legs_by_id, proposals)
    assert set(choose_best_duties(legal_duties)) == {"FIRST_HALF", "SECOND_HALF"}


def test_fewer_crews_wins_when_coverage_is_equal():
    legs_by_id = {leg.id: leg for leg in [
        Leg("L1", "A", "B", 0, 20),
        Leg("L2", "B", "C", 35, 55),
    ]}
    proposals = {"BOTH": ["L1", "L2"], "ONLY_L1": ["L1"], "ONLY_L2": ["L2"]}
    legal_duties = find_legal_duties(legs_by_id, proposals)
    assert choose_best_duties(legal_duties) == ["BOTH"]


def test_less_waiting_wins_when_coverage_and_crews_are_equal():
    legs_by_id = {leg.id: leg for leg in [
        Leg("T1", "A", "B", 0, 20),
        Leg("T2", "B", "C", 35, 55),
        Leg("T3", "B", "C", 60, 80),
    ]}
    proposals = {"SHORT_WAIT": ["T1", "T2"], "LONG_WAIT": ["T1", "T3"]}
    legal_duties = find_legal_duties(legs_by_id, proposals)
    assert choose_best_duties(legal_duties) == ["SHORT_WAIT"]


def test_no_legs_gives_empty_plan():
    assert choose_best_duties(find_legal_duties({}, {})) == []


@pytest.fixture
def example_legs_by_id():
    return {leg.id: leg for leg in [
        Leg("L1", "A", "B", 0, 20),
        Leg("L2", "B", "C", 35, 55),
        Leg("L3", "C", "D", 70, 90),
        Leg("L4", "X", "Y", 8, 30),
        Leg("L5", "Y", "Z", 45, 65),
    ]}


@pytest.fixture
def example_proposals():
    return {
        "P1": ["L1", "L2", "L3"],
        "P2": ["L1", "L2"],
        "P3": ["L2", "L3"],
        "P4": ["L4", "L5"],
    }


def test_validator_accepts_correct_base_plan(example_legs_by_id, example_proposals):
    plan = {"snapshot": "base", "selected": ["P1", "P4"], "uncovered": [], "status": "COMPLETE"}
    assert validate_plan(plan, "base", example_legs_by_id, example_proposals) == []


def test_validator_accepts_legal_plan_even_if_not_best(example_legs_by_id, example_proposals):
    plan = {"snapshot": "base", "selected": ["P4"], "uncovered": ["L1", "L2", "L3"], "status": "PARTIAL"}
    assert validate_plan(plan, "base", example_legs_by_id, example_proposals) == []


def test_validator_rejects_plan_made_invalid_by_update(example_legs_by_id, example_proposals):
    delayed_legs_by_id = dict(example_legs_by_id)
    delayed_legs_by_id["L3"] = replace(example_legs_by_id["L3"], arrive=95)
    plan = {"snapshot": "delay-L3", "selected": ["P1", "P4"], "uncovered": [], "status": "COMPLETE"}
    assert validate_plan(plan, "delay-L3", delayed_legs_by_id, example_proposals) != []


def test_validator_rejects_wrong_snapshot_label(example_legs_by_id, example_proposals):
    plan = {"snapshot": "oops", "selected": ["P1", "P4"], "uncovered": [], "status": "COMPLETE"}
    assert validate_plan(plan, "base", example_legs_by_id, example_proposals) != []


def test_validator_rejects_unknown_duty(example_legs_by_id, example_proposals):
    plan = {"snapshot": "base", "selected": ["P9"], "uncovered": ["L1", "L2", "L3", "L4", "L5"], "status": "PARTIAL"}
    assert validate_plan(plan, "base", example_legs_by_id, example_proposals) != []


def test_validator_rejects_three_duties(example_legs_by_id):
    proposals = {"A": ["L1"], "B": ["L2"], "C": ["L3"]}
    plan = {"snapshot": "base", "selected": ["A", "B", "C"], "uncovered": ["L4", "L5"], "status": "PARTIAL"}
    assert validate_plan(plan, "base", example_legs_by_id, proposals) != []


def test_validator_rejects_leg_flown_twice(example_legs_by_id, example_proposals):
    plan = {"snapshot": "base", "selected": ["P2", "P3"], "uncovered": ["L4", "L5"], "status": "PARTIAL"}
    assert validate_plan(plan, "base", example_legs_by_id, example_proposals) != []


def test_validator_rejects_repeated_duty(example_legs_by_id, example_proposals):
    plan = {"snapshot": "base", "selected": ["P4", "P4"], "uncovered": ["L1", "L2", "L3"], "status": "PARTIAL"}
    assert validate_plan(plan, "base", example_legs_by_id, example_proposals) != []


def test_validator_rejects_wrong_uncovered_list(example_legs_by_id, example_proposals):
    plan = {"snapshot": "base", "selected": ["P4"], "uncovered": ["L1"], "status": "PARTIAL"}
    assert validate_plan(plan, "base", example_legs_by_id, example_proposals) != []


def test_validator_rejects_duplicate_in_uncovered(example_legs_by_id, example_proposals):
    plan = {"snapshot": "base", "selected": ["P4"], "uncovered": ["L1", "L1", "L2", "L3"], "status": "PARTIAL"}
    assert validate_plan(plan, "base", example_legs_by_id, example_proposals) != []


def test_validator_rejects_wrong_status(example_legs_by_id, example_proposals):
    plan = {"snapshot": "base", "selected": ["P4"], "uncovered": ["L1", "L2", "L3"], "status": "COMPLETE"}
    assert validate_plan(plan, "base", example_legs_by_id, example_proposals) != []


def test_validator_rejects_missing_keys(example_legs_by_id, example_proposals):
    assert validate_plan({"snapshot": "base"}, "base", example_legs_by_id, example_proposals) != []


def test_example_file_matches_expected_output():
    with open("examples/example_input.json") as input_file:
        result = plan_all_snapshots(json.load(input_file))

    base_plan, delayed_plan = result["plans"]
    assert base_plan["snapshot"] == "base"
    assert set(base_plan["selected"]) == {"P1", "P4"}
    assert base_plan["uncovered"] == []
    assert base_plan["status"] == "COMPLETE"

    assert delayed_plan["snapshot"] == "delay-L3"
    assert set(delayed_plan["selected"]) in ({"P2", "P4"}, {"P3", "P4"})
    assert len(delayed_plan["uncovered"]) == 1
    assert delayed_plan["status"] == "PARTIAL"


def test_updates_accumulate_and_can_restore_a_duty():
    input_data = {
        "legs": [
            {"id": "L1", "origin": "A", "destination": "B", "depart": 0, "arrive": 20},
            {"id": "L2", "origin": "B", "destination": "C", "depart": 35, "arrive": 55},
            {"id": "L3", "origin": "C", "destination": "D", "depart": 70, "arrive": 90},
        ],
        "proposals": {"P1": ["L1", "L2", "L3"], "P2": ["L1", "L2"]},
        "updates": [
            {"name": "delay", "leg": "L3", "depart": 70, "arrive": 95},
            {"name": "recover", "leg": "L3", "depart": 70, "arrive": 90},
        ],
    }
    plans = plan_all_snapshots(input_data)["plans"]
    assert [plan["snapshot"] for plan in plans] == ["base", "delay", "recover"]
    assert plans[0]["selected"] == ["P1"]
    assert plans[1]["selected"] == ["P2"]
    assert plans[2]["selected"] == ["P1"]


def test_empty_timetable_is_complete():
    result = plan_all_snapshots({"legs": [], "proposals": {}, "updates": []})
    assert result["plans"] == [
        {"snapshot": "base", "selected": [], "uncovered": [], "status": "COMPLETE"}
    ]

def test_my_example_changes_best_plan_after_delay():
    with open("examples/my_example.json") as input_file:
        result = plan_all_snapshots(json.load(input_file))

    base_plan, delayed_plan = result["plans"]

    assert set(base_plan["selected"]) == {"D301", "D302"}
    assert base_plan["uncovered"] == []
    assert base_plan["status"] == "COMPLETE"

    assert delayed_plan["snapshot"] == "delay-FL303"
    assert set(delayed_plan["selected"]) == {"D302", "D303"}
    assert delayed_plan["uncovered"] == ["FL303"]
    assert delayed_plan["status"] == "PARTIAL"