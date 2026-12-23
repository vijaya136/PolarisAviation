from dataclasses import dataclass

MINIMUM_CONNECTION_MINUTES = 15
MAXIMUM_DUTY_SPAN_MINUTES = 90


@dataclass(frozen=True)
class Leg:
    id: str
    origin: str
    destination: str
    depart: int
    arrive: int


def is_duty_legal(duty_legs):
    # Linear scan over adjacent pairs
    for previous_leg, next_leg in zip(duty_legs, duty_legs[1:]):
        if previous_leg.destination != next_leg.origin:
            return False
        if next_leg.depart - previous_leg.arrive < MINIMUM_CONNECTION_MINUTES:
            return False
    return duty_legs[-1].arrive - duty_legs[0].depart <= MAXIMUM_DUTY_SPAN_MINUTES


def calculate_total_waiting_minutes(duty_legs):
    # Linear scan over adjacent pairs, summing the gaps
    return sum(
        next_leg.depart - previous_leg.arrive
        for previous_leg, next_leg in zip(duty_legs, duty_legs[1:])
    )