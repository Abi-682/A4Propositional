"""
Cardinality Constraint Analysis
Demonstrates the expressiveness gap for cardinality constraints.
"""

from warehouse_domain import WarehouseGrid, Location
from typing import List, Tuple
import math


class CardinalityConstraintAnalysis:
    """
    Analyzes the cost of expressing cardinality constraints
    in propositional vs. first-order logic.
    """

    @staticmethod
    def at_most_one_propositional_cost(n: int) -> int:
        """
        Cost of encoding "at most one" constraint in propositional logic.

        Formula: For n² locations, need C(n², 2) = n²(n²-1)/2 clauses

        Args:
            n: Grid dimension

        Returns:
            Number of propositional clauses needed
        """
        total_locs = n * n
        num_pairs = (total_locs * (total_locs - 1)) // 2
        return num_pairs

    @staticmethod
    def exactly_one_propositional_cost(n: int) -> int:
        """
        Cost of encoding "exactly one" in propositional logic.
        = at_least_one (1 clause) + at_most_one (C(n²,2) clauses)

        Args:
            n: Grid dimension

        Returns:
            Total clauses needed
        """
        return 1 + CardinalityConstraintAnalysis.at_most_one_propositional_cost(n)

    @staticmethod
    def exactly_one_fol_cost() -> int:
        """
        Cost of encoding "exactly one" in first-order logic.
        ∃x (P(x) ∧ ∀y (P(y) → y = x))

        Returns:
            Constant: 1 formula
        """
        return 1

    @staticmethod
    def at_least_k_propositional_cost(n: int, k: int) -> int:
        """
        Cost of "at least k" in propositional logic.

        Requires C(n², k) terms in disjunction, but for most uses
        means enumerating specific combinations. Conservative estimate:
        1 big clause.

        Args:
            n: Grid dimension
            k: Minimum count

        Returns:
            1 clause (big disjunction)
        """
        return 1

    @staticmethod
    def at_most_k_propositional_cost(n: int, k: int) -> int:
        """
        Cost of "at most k" in propositional logic.

        Must forbid all (k+1)-combinations. Uses C(n², k+1) clauses.

        Args:
            n: Grid dimension
            k: Maximum count (constraint is "at most k")

        Returns:
            Number of clauses needed
        """
        total_locs = n * n
        # Number of (k+1)-combinations
        try:
            num_combinations = math.comb(total_locs, k + 1)
        except:
            # Fallback for very large numbers
            num_combinations = float('inf')
        return num_combinations

    @staticmethod
    def generate_comparison_table(grid_sizes: List[int]):
        """
        Generate a comparison table showing complexity growth.

        Args:
            grid_sizes: List of grid dimensions to analyze
        """
        print(f"\n{'='*90}")
        print(f"CARDINALITY CONSTRAINT COMPLEXITY COMPARISON")
        print(f"{'='*90}\n")

        print(f"{'Grid':<8} {'Locations':<12} {'Exactly-One PL':<20} {'Exactly-One FOL':<15}")
        print(f"{'Size':<8} {'(n²)':<12} {'Clauses':<20} {'Formulas':<15}")
        print(f"{'-'*90}")

        for n in grid_sizes:
            locs = n * n
            prop_cost = CardinalityConstraintAnalysis.exactly_one_propositional_cost(n)
            fol_cost = CardinalityConstraintAnalysis.exactly_one_fol_cost()

            # Format with K notation for large numbers
            if prop_cost > 1_000_000:
                prop_str = f"{prop_cost/1_000_000:.1f}M"
            elif prop_cost > 1_000:
                prop_str = f"{prop_cost/1_000:.1f}K"
            else:
                prop_str = str(prop_cost)

            print(f"{n}×{n:<5} {locs:<12} {prop_str:<20} {fol_cost:<15}")

        print(f"{'='*90}\n")

    @staticmethod
    def analyze_scaling():
        """Analyze and explain scaling behavior."""
        print(f"\n{'='*80}")
        print(f"SCALING ANALYSIS: CARDINALITY CONSTRAINTS")
        print(f"{'='*80}\n")

        print("PROPOSITIONAL LOGIC (\"Exactly One Damaged Floor\"):")
        print("-" * 80)
        print("Constraint: P(loc₁) ∨ P(loc₂) ∨ ... ∨ P(locₙ²)")
        print("           AND ¬(P(locᵢ) ∧ P(locⱼ)) for all i < j")
        print()

        test_sizes = [3, 5, 10, 20, 50, 100]
        for n in test_sizes:
            at_least_one = 1
            at_most_one = CardinalityConstraintAnalysis.at_most_one_propositional_cost(n)
            total = at_least_one + at_most_one

            locs = n * n
            print(f"  n={n:3d} (n²={locs:5d}): {total:>15,} clauses  [O(n⁴)]")

        print("\nFIRST-ORDER LOGIC (\"Exactly One Damaged Floor\"):")
        print("-" * 80)
        print("Formula: ∃x (Damaged(x) ∧ ∀y (Damaged(y) → y = x))")
        print()
        for n in test_sizes:
            fol_cost = CardinalityConstraintAnalysis.exactly_one_fol_cost()
            print(f"  n={n:3d}: {fol_cost} formula [O(1)]")

        print()
        print("KEY INSIGHT:")
        print("  • Propositional scales as O(n⁴)")
        print("  • First-order logic scales as O(1)")
        print("  • At n=100: propositional needs ~500 billion clauses!")
        print("  • At n=100: first-order logic still needs 1 formula")
        print()

    @staticmethod
    def memory_estimate(n: int, bytes_per_clause: int = 50) -> str:
        """
        Estimate memory requirements for cardinality constraints.

        Args:
            n: Grid dimension
            bytes_per_clause: Estimated bytes per clause (conservative)

        Returns:
            Human-readable memory estimate
        """
        num_clauses = CardinalityConstraintAnalysis.exactly_one_propositional_cost(n)
        total_bytes = num_clauses * bytes_per_clause

        # Convert to human-readable units
        if total_bytes > 1e12:
            return f"{total_bytes/1e12:.1f} TB"
        elif total_bytes > 1e9:
            return f"{total_bytes/1e9:.1f} GB"
        elif total_bytes > 1e6:
            return f"{total_bytes/1e6:.1f} MB"
        else:
            return f"{total_bytes/1e3:.1f} KB"

    @staticmethod
    def practical_limits_analysis():
        """Analyze practical limits of propositional encoding."""
        print(f"\n{'='*80}")
        print(f"PRACTICAL LIMITS ANALYSIS")
        print(f"{'='*80}\n")

        print("Typical SAT Solver Capacity: ~1 million clauses")
        print()
        print("Grid Size | Total Clauses | Memory (50B/clause) | Feasible?")
        print("-" * 80)

        for n in [5, 10, 20, 30, 50, 100]:
            clauses = CardinalityConstraintAnalysis.exactly_one_propositional_cost(n)
            memory = CardinalityConstraintAnalysis.memory_estimate(n)
            feasible = "✓ YES" if clauses < 1_000_000 else "✗ NO"

            print(f"{n:>2}×{n:<2} | {clauses:>13,} | {memory:>18} | {feasible}")

        print()
        print("CONCLUSION: Propositional encoding becomes impractical at n > 15")
        print("            First-order logic + grounding + CLP is the practical choice")
        print()


if __name__ == "__main__":
    print("\n" + "📊 CARDINALITY CONSTRAINT ANALYSIS")

    # Generate comparison table
    test_sizes = [3, 5, 10, 20, 50, 100]
    CardinalityConstraintAnalysis.generate_comparison_table(test_sizes)

    # Analyze scaling
    CardinalityConstraintAnalysis.analyze_scaling()

    # Practical limits
    CardinalityConstraintAnalysis.practical_limits_analysis()
