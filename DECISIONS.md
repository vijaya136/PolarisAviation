QUESTION A. How does your code choose between competing duties? Point to the relevant function. Explain why it
finds the best combination, or give a specific case it can miss.

EXPLANATION : The choice is made in `choose_best_duties` in `planner/search.py`. Before it runs, `find_legal_duties` throws out every duty that breaks a rule: a station mismatch, a connection under 15 minutes, or a span over 90 minutes.
I then try every option: no duty, each single duty, and each pair. I skip a pair if both duties fly the same leg. The rest are ranked by most legs covered, then fewest crews, then least waiting time. If two options tie on all three, I keep the one found first.
It finds the best combination because there are only two crews, so every possible plan has at most two duties, and I check all of them. "Best" here means best among the proposed duties, as my code never builds new ones. It also assumes the input is well formed. For example, a proposal with no legs would raise an error.
The cost is that the number of pairs grows with the square of the number of duties. That makes it slower on large inputs, but not less accurate.

QUESTION B: Create a small example of your own. Change one flight time so the best plan changes. Give the
chosen duty IDs before and after, the times that matter, and the rule that forces the switch.

EXPLANATION: My example is in `examples/my_example.json`. It has six flights on the route Hyderabad, Bengaluru, Chennai, Kochi, with times in minutes.

| Duty | Flights | Start to end | Span |
|---|---|---|---|
| D301 | FL301, FL302, FL303 | 100 to 190 | 90 |
| D302 | FL304, FL305, FL306 | 105 to 195 | 90 |
| D303 | FL301, FL302 | 100 to 155 | 55 |
| D304 | FL305, FL306 | 140 to 195 | 55 |

At the start, the code picks **D301 and D302**, which cover all six flights(RULE 1 won - covering the max legs).
I then delay the arrival of FL303 from 190 to 195. D301 now runs from 100 to 195, which is 95 minutes. Its connections are still 15 minutes each, so the only rule it breaks is the **90-minute maximum duty span**.
After the delay, the code picks **D302 and D303**. They cover five flights and leave FL303 uncovered. The other pairs are worse: D303 with D304 covers only four, and D302 with D304 is not allowed because both fly FL305 and FL306.
The test for this is `test_my_example_changes_best_plan_after_delay`.

QUESTION C:  Describe one design choice you considered and an alternative you set aside. Name a test from your
submission that would catch a mistake in your chosen approach, and explain how.

EXPLANATION: I chose to check every pair of legal duties. The alternative was a greedy method: take the longest duty first (the one with the most legs), then add the best one that does not overlap it.
Greedy does less work, but its first pick can block a better pair. With only two crews, checking every pair is still short and simple, so I preferred the method that cannot miss the best answer.
The test is `test_longest_duty_first_would_lose_coverage`. It has three legal duties: `LONGEST` (L2, L3, L4), `FIRST_HALF` (L1, L2) and `SECOND_HALF` (L4, L5). A greedy method takes `LONGEST`, which overlaps both of the others, so it covers only three legs. The test expects `FIRST_HALF` and `SECOND_HALF`, which cover four. If my search ever behaved like greedy here, this test would fail.