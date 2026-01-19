#!/usr/bin/env python3
"""
D&D 5e (2014 PHB) Ability Score Generation Analysis

Compares the three official PHB methods:
1. 4d6 drop lowest (rolling)
2. Standard Array (8, 10, 12, 13, 14, 15)
3. Point Buy (27 points, scores 8-15)

Sources:
- D&D 5e 2014 Player's Handbook
"""

import random
from collections import defaultdict
from typing import List
import statistics


# Fixed arrays for deterministic methods
STANDARD_ARRAY = [15, 14, 13, 12, 10, 8]

# Point Buy costs: score -> cost
POINT_BUY_COSTS = {8: 0, 9: 1, 10: 2, 11: 3, 12: 4, 13: 5, 14: 7, 15: 9}
POINT_BUY_BUDGET = 27


def roll_4d6_drop_lowest() -> int:
    """Roll 4d6, drop the lowest die, sum the rest."""
    dice = [random.randint(1, 6) for _ in range(4)]
    dice.sort(reverse=True)
    return sum(dice[:3])


def generate_rolled_scores() -> List[int]:
    """Generate 6 ability scores using 4d6 drop lowest."""
    return sorted([roll_4d6_drop_lowest() for _ in range(6)], reverse=True)


def get_optimal_point_buy() -> List[int]:
    """
    Return the optimal point buy allocation for highest total.
    With 27 points, the best spread is: 15, 15, 15, 8, 8, 8 (27 points exactly)
    """
    return [15, 15, 15, 8, 8, 8]


def check_criterion_1(scores: List[int]) -> bool:
    """Criterion 1: An 18 with 2+ scores of 14+"""
    has_18 = 18 in scores
    count_14_plus = sum(1 for s in scores if s >= 14)
    return has_18 and count_14_plus >= 2


def check_criterion_2(scores: List[int]) -> bool:
    """Criterion 2: A 16+ with 3+ scores of 14+"""
    has_16_plus = any(s >= 16 for s in scores)
    count_14_plus = sum(1 for s in scores if s >= 14)
    return has_16_plus and count_14_plus >= 3


def main():
    num_simulations = 100000
    random.seed(42)

    print("=" * 70)
    print("D&D 5e PHB ABILITY SCORE METHOD COMPARISON")
    print("=" * 70)

    # ========== FIXED METHODS ==========
    print("\n" + "-" * 70)
    print("FIXED METHODS (Deterministic)")
    print("-" * 70)

    # Standard Array
    print("\n1. STANDARD ARRAY: [15, 14, 13, 12, 10, 8]")
    print(f"   Total: {sum(STANDARD_ARRAY)}")
    print(f"   Highest possible score: 15")
    print(f"   Scores of 14+: 2")
    print(f"   Can get an 18? NO")
    print(f"   Meets Criterion 1 (18 + 2x14+)? NO")
    print(f"   Meets Criterion 2 (16+ + 3x14+)? NO")

    # Point Buy (optimal)
    optimal_pb = get_optimal_point_buy()
    print(f"\n2. POINT BUY (optimal): {optimal_pb}")
    print(f"   Total: {sum(optimal_pb)}")
    print(f"   Highest possible score: 15")
    print(f"   Can get an 18? NO")
    print(f"   Meets Criterion 1 (18 + 2x14+)? NO")
    print(f"   Meets Criterion 2 (16+ + 3x14+)? NO")

    # Alternative point buy for more balanced stats
    balanced_pb = [15, 14, 14, 10, 10, 8]  # costs: 9+7+7+2+2+0 = 27
    print(f"\n   POINT BUY (balanced): {balanced_pb}")
    print(f"   Total: {sum(balanced_pb)}")
    print(f"   Scores of 14+: 3")

    # ========== 4D6 DROP LOWEST SIMULATION ==========
    print("\n" + "-" * 70)
    print("4D6 DROP LOWEST (Rolling) - Simulated")
    print("-" * 70)
    print(f"\nRunning {num_simulations:,} simulations...")

    # Track statistics
    all_scores = []
    all_totals = []
    all_maxes = []
    has_18_count = 0
    criterion_1_count = 0
    criterion_2_count = 0
    either_count = 0
    score_distribution = defaultdict(int)
    max_score_distribution = defaultdict(int)

    for _ in range(num_simulations):
        scores = generate_rolled_scores()
        all_scores.append(scores)
        all_totals.append(sum(scores))
        all_maxes.append(max(scores))

        # Track individual score distribution
        for s in scores:
            score_distribution[s] += 1

        # Track max score distribution
        max_score_distribution[max(scores)] += 1

        # Check for 18
        if 18 in scores:
            has_18_count += 1

        # Check criteria
        c1 = check_criterion_1(scores)
        c2 = check_criterion_2(scores)
        if c1:
            criterion_1_count += 1
        if c2:
            criterion_2_count += 1
        if c1 or c2:
            either_count += 1

    # Calculate stats
    avg_total = statistics.mean(all_totals)
    avg_max = statistics.mean(all_maxes)
    std_total = statistics.stdev(all_totals)

    print(f"\n3. 4D6 DROP LOWEST RESULTS:")
    print(f"   Average total: {avg_total:.2f} (std dev: {std_total:.2f})")
    print(f"   Average highest score: {avg_max:.2f}")
    print(f"   Range of totals: {min(all_totals)} - {max(all_totals)}")

    print(f"\n   CHANCE OF GETTING AN 18: {has_18_count / num_simulations * 100:.2f}%")

    print(f"\n   Chance of max score being:")
    for score in range(18, 12, -1):
        count = max_score_distribution.get(score, 0)
        pct = count / num_simulations * 100
        print(f"      {score}: {pct:.2f}%")

    print(f"\n   Meets Criterion 1 (18 + 2x14+): {criterion_1_count / num_simulations * 100:.2f}%")
    print(f"   Meets Criterion 2 (16+ + 3x14+): {criterion_2_count / num_simulations * 100:.2f}%")
    print(f"   Meets Either Criterion: {either_count / num_simulations * 100:.2f}%")

    # ========== COMPARISON TABLE ==========
    print("\n" + "=" * 70)
    print("COMPARISON SUMMARY")
    print("=" * 70)

    print(f"\n{'Method':<25} {'Total':>10} {'Max Score':>12} {'Can get 18?':>14}")
    print("-" * 70)
    print(f"{'Standard Array':<25} {sum(STANDARD_ARRAY):>10} {max(STANDARD_ARRAY):>12} {'NO':>14}")
    print(f"{'Point Buy (optimal)':<25} {sum(optimal_pb):>10} {max(optimal_pb):>12} {'NO':>14}")
    print(f"{'4d6 Drop Lowest (avg)':<25} {avg_total:>10.1f} {avg_max:>12.1f} {f'YES ({has_18_count/num_simulations*100:.1f}%)':>14}")

    # ========== VERDICT ==========
    print("\n" + "=" * 70)
    print("VERDICT")
    print("=" * 70)

    print(f"""
For your criteria:
  - Criterion 1: 18 with 2+ scores of 14+
  - Criterion 2: 16+ with 3+ scores of 14+

STANDARD ARRAY and POINT BUY cannot meet either criterion.
  - They cap at 15, so no 18 or 16+ is possible.

4D6 DROP LOWEST is the ONLY PHB method that can meet your criteria:
  - {has_18_count / num_simulations * 100:.2f}% chance of rolling at least one 18
  - {criterion_1_count / num_simulations * 100:.2f}% chance of Criterion 1 (18 + 2x14+)
  - {criterion_2_count / num_simulations * 100:.2f}% chance of Criterion 2 (16+ + 3x14+)
  - {either_count / num_simulations * 100:.2f}% chance of meeting either criterion

BEST METHOD: 4d6 Drop Lowest (it's the only option that can give you an 18)
""")

    print("=" * 70)


if __name__ == "__main__":
    main()
