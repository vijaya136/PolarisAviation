from planner.duty import Leg, is_duty_legal, calculate_total_waiting_minutes
from planner.duty import Leg, is_duty_legal, calculate_total_waiting_minutes
from planner.search import find_legal_duties, choose_best_duties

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

