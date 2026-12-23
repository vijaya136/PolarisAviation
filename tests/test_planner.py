from planner.duty import Leg, is_duty_legal, calculate_total_waiting_minutes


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