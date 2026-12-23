from itertools import combinations

from planner.duty import is_duty_legal, calculate_total_waiting_minutes

NUMBER_OF_CREWS = 2


def find_legal_duties(legs_by_id, proposals):
    # Filtering by predicate
    legal_duties = {}
    for duty_id, leg_ids in proposals.items():
        duty_legs = [legs_by_id[leg_id] for leg_id in leg_ids]
        if is_duty_legal(duty_legs):
            legal_duties[duty_id] = duty_legs
    return legal_duties


def choose_best_duties(legal_duties):
    # Exhaustive subset enumeration with lexicographic tuple comparison
    best_duty_ids = ()
    best_score = None
    for crews_used in range(NUMBER_OF_CREWS + 1):
        for chosen_duty_ids in combinations(legal_duties, crews_used):
            covered_leg_ids = [
                leg.id for duty_id in chosen_duty_ids for leg in legal_duties[duty_id]
            ]
            if len(set(covered_leg_ids)) < len(covered_leg_ids):
                continue
            total_waiting_minutes = sum(
                calculate_total_waiting_minutes(legal_duties[duty_id])
                for duty_id in chosen_duty_ids
            )
            score = (-len(covered_leg_ids), crews_used, total_waiting_minutes)
            if best_score is None or score < best_score:
                best_score = score
                best_duty_ids = chosen_duty_ids
    return list(best_duty_ids)