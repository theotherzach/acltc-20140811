#!/usr/bin/env python3
"""
D&D 5e (2014 PHB) Ability Score Generation Analysis

This script simulates different ability score generation methods and calculates
the probability of achieving:
1. An ability score of 18 with 2 or more scores of 14+
2. An ability score of 16+ with 3 or more scores of 14+

Methods tested:
- 4d6 drop lowest (PHB standard rolling method)
- 3d6 straight (classic/old school method)
- 5d6 drop 2 lowest (common house rule for heroic stats)
- 2d6+6 (guaranteed minimum 8, house rule)
- 4d6 drop lowest, reroll 1s (house rule for higher stats)

Note: Standard Array (8,10,12,13,14,15) and Point Buy (max 15) cannot
achieve either target since they cap at 15.

Sources:
- D&D 5e 2014 Player's Handbook
- https://www.enworld.org/threads/compilation-of-alternate-ability-score-generation-methods.597176/
- https://www.dicedragons.co.uk/blogs/tabletop-tips/how-to-roll-for-stats-dnd
"""

import random
from collections import defaultdict
from typing import Callable, List, Tuple
import statistics


def roll_dice(num_dice: int, sides: int = 6) -> List[int]:
    """Roll a number of dice with given sides."""
    return [random.randint(1, sides) for _ in range(num_dice)]


def method_4d6_drop_lowest() -> int:
    """Roll 4d6, drop the lowest die, sum the rest. PHB standard."""
    dice = roll_dice(4)
    dice.sort(reverse=True)
    return sum(dice[:3])


def method_3d6_straight() -> int:
    """Roll 3d6, sum all dice. Classic old-school method."""
    return sum(roll_dice(3))


def method_5d6_drop_2_lowest() -> int:
    """Roll 5d6, drop the 2 lowest dice, sum the rest. Heroic variant."""
    dice = roll_dice(5)
    dice.sort(reverse=True)
    return sum(dice[:3])


def method_2d6_plus_6() -> int:
    """Roll 2d6+6. Guarantees minimum of 8, maximum of 18."""
    return sum(roll_dice(2)) + 6


def method_4d6_drop_lowest_reroll_ones() -> int:
    """Roll 4d6 drop lowest, but reroll any 1s once."""
    dice = roll_dice(4)
    # Reroll any 1s once
    dice = [random.randint(1, 6) if d == 1 else d for d in dice]
    dice.sort(reverse=True)
    return sum(dice[:3])


def method_4d6_drop_lowest_reroll_all_ones() -> int:
    """Roll 4d6 drop lowest, keep rerolling 1s until no 1s remain."""
    dice = roll_dice(4)
    # Keep rerolling 1s until none remain
    dice = [random.randint(2, 6) if d == 1 else d for d in dice]
    while 1 in dice:
        dice = [random.randint(2, 6) if d == 1 else d for d in dice]
    dice.sort(reverse=True)
    return sum(dice[:3])


def generate_ability_scores(method: Callable[[], int], num_scores: int = 6) -> List[int]:
    """Generate a set of ability scores using the given method."""
    return [method() for _ in range(num_scores)]


def check_criterion_1(scores: List[int]) -> bool:
    """
    Criterion 1: An ability score of 18 with 2 or more scores of 14+

    Returns True if:
    - At least one score is exactly 18
    - At least 2 scores are 14 or higher (including the 18)
    """
    has_18 = 18 in scores
    count_14_plus = sum(1 for s in scores if s >= 14)
    return has_18 and count_14_plus >= 2


def check_criterion_2(scores: List[int]) -> bool:
    """
    Criterion 2: An ability score of 16+ with 3 or more scores of 14+

    Returns True if:
    - At least one score is 16 or higher
    - At least 3 scores are 14 or higher (including any 16+ scores)
    """
    has_16_plus = any(s >= 16 for s in scores)
    count_14_plus = sum(1 for s in scores if s >= 14)
    return has_16_plus and count_14_plus >= 3


def simulate_method(
    method: Callable[[], int],
    method_name: str,
    num_simulations: int = 100000
) -> dict:
    """
    Run simulations for a given method and return statistics.
    """
    criterion_1_successes = 0
    criterion_2_successes = 0
    either_criterion_successes = 0
    both_criteria_successes = 0

    all_totals = []
    all_maxes = []
    all_mins = []
    count_14_plus_list = []

    for _ in range(num_simulations):
        scores = generate_ability_scores(method)

        c1 = check_criterion_1(scores)
        c2 = check_criterion_2(scores)

        if c1:
            criterion_1_successes += 1
        if c2:
            criterion_2_successes += 1
        if c1 or c2:
            either_criterion_successes += 1
        if c1 and c2:
            both_criteria_successes += 1

        all_totals.append(sum(scores))
        all_maxes.append(max(scores))
        all_mins.append(min(scores))
        count_14_plus_list.append(sum(1 for s in scores if s >= 14))

    return {
        'method_name': method_name,
        'num_simulations': num_simulations,
        'criterion_1_prob': criterion_1_successes / num_simulations * 100,
        'criterion_2_prob': criterion_2_successes / num_simulations * 100,
        'either_prob': either_criterion_successes / num_simulations * 100,
        'both_prob': both_criteria_successes / num_simulations * 100,
        'avg_total': statistics.mean(all_totals),
        'avg_max': statistics.mean(all_maxes),
        'avg_min': statistics.mean(all_mins),
        'avg_14_plus_count': statistics.mean(count_14_plus_list),
        'std_total': statistics.stdev(all_totals),
    }


def print_results(results: List[dict]) -> None:
    """Print formatted results table."""
    print("\n" + "=" * 100)
    print("D&D 5e ABILITY SCORE GENERATION METHOD ANALYSIS")
    print("=" * 100)
    print(f"\nSimulations per method: {results[0]['num_simulations']:,}")
    print("\nCriteria:")
    print("  1. An ability score of 18 with 2+ scores of 14+")
    print("  2. An ability score of 16+ with 3+ scores of 14+")

    print("\n" + "-" * 100)
    print(f"{'Method':<35} {'Crit 1':>10} {'Crit 2':>10} {'Either':>10} {'Both':>10}")
    print("-" * 100)

    for r in sorted(results, key=lambda x: x['either_prob'], reverse=True):
        print(f"{r['method_name']:<35} {r['criterion_1_prob']:>9.2f}% {r['criterion_2_prob']:>9.2f}% "
              f"{r['either_prob']:>9.2f}% {r['both_prob']:>9.2f}%")

    print("\n" + "-" * 100)
    print(f"{'Method':<35} {'Avg Total':>10} {'Std Dev':>10} {'Avg Max':>10} {'Avg Min':>10} {'Avg #14+':>10}")
    print("-" * 100)

    for r in sorted(results, key=lambda x: x['avg_total'], reverse=True):
        print(f"{r['method_name']:<35} {r['avg_total']:>10.2f} {r['std_total']:>10.2f} "
              f"{r['avg_max']:>10.2f} {r['avg_min']:>10.2f} {r['avg_14_plus_count']:>10.2f}")

    print("\n" + "=" * 100)
    print("CONCLUSIONS")
    print("=" * 100)

    # Find best for each criterion
    best_c1 = max(results, key=lambda x: x['criterion_1_prob'])
    best_c2 = max(results, key=lambda x: x['criterion_2_prob'])
    best_either = max(results, key=lambda x: x['either_prob'])

    print(f"\nBest for Criterion 1 (18 + 2x14+):")
    print(f"  {best_c1['method_name']}: {best_c1['criterion_1_prob']:.2f}%")

    print(f"\nBest for Criterion 2 (16+ + 3x14+):")
    print(f"  {best_c2['method_name']}: {best_c2['criterion_2_prob']:.2f}%")

    print(f"\nBest for Either Criterion:")
    print(f"  {best_either['method_name']}: {best_either['either_prob']:.2f}%")

    # Compare to PHB standard
    phb_standard = next(r for r in results if 'PHB' in r['method_name'])
    print(f"\nPHB Standard (4d6 drop lowest) for reference:")
    print(f"  Criterion 1: {phb_standard['criterion_1_prob']:.2f}%")
    print(f"  Criterion 2: {phb_standard['criterion_2_prob']:.2f}%")
    print(f"  Either: {phb_standard['either_prob']:.2f}%")


def main():
    """Main function to run all simulations."""
    print("Running D&D 5e Ability Score Generation Analysis...")
    print("This may take a moment...\n")

    # Define all methods to test
    methods = [
        (method_4d6_drop_lowest, "4d6 drop lowest (PHB standard)"),
        (method_3d6_straight, "3d6 straight (classic)"),
        (method_5d6_drop_2_lowest, "5d6 drop 2 lowest (heroic)"),
        (method_2d6_plus_6, "2d6+6 (guaranteed 8-18)"),
        (method_4d6_drop_lowest_reroll_ones, "4d6 drop low, reroll 1s once"),
        (method_4d6_drop_lowest_reroll_all_ones, "4d6 drop low, no 1s allowed"),
    ]

    # Run simulations
    num_simulations = 100000
    results = []

    for method_func, method_name in methods:
        print(f"  Simulating: {method_name}...")
        result = simulate_method(method_func, method_name, num_simulations)
        results.append(result)

    # Print results
    print_results(results)

    # Additional analysis: probability distributions for PHB method
    print("\n" + "=" * 100)
    print("DETAILED BREAKDOWN: 4d6 Drop Lowest (PHB Standard)")
    print("=" * 100)

    # Count specific outcomes
    outcomes = defaultdict(int)
    for _ in range(100000):
        scores = generate_ability_scores(method_4d6_drop_lowest)
        max_score = max(scores)
        count_14_plus = sum(1 for s in scores if s >= 14)
        outcomes[(max_score, count_14_plus)] += 1

    print("\nMax Score vs Count of 14+ Scores (percentage):")
    print(f"{'Max Score':<12}", end="")
    for count in range(7):
        print(f"{count} x 14+:".rjust(10), end="")
    print()

    for max_score in range(18, 14, -1):
        print(f"{max_score:<12}", end="")
        for count in range(7):
            prob = outcomes.get((max_score, count), 0) / 1000
            print(f"{prob:>9.2f}%", end="")
        print()

    print("\n" + "=" * 100)
    print("\nNote: Standard Array (8,10,12,13,14,15) and Point Buy (max 15)")
    print("cannot achieve either criterion as they cap at 15 before racial bonuses.")
    print("=" * 100)


if __name__ == "__main__":
    random.seed(42)  # For reproducibility
    main()
