"""
Comprehensive Analysis and Comparison Module
Analyzes expressiveness gap between propositional and first-order logic.
"""

from .warehouse_domain import WarehouseGrid, WarehouseState, Location
from .fol_knowledge_base import FOLKnowledgeBase
from .propositional_encoder import PropositionalEncoder
from .grounder import FOLGrounder, CardinalityGrounder
from .cardinality_constraint import CardinalityConstraintAnalysis
from typing import List, Dict, Tuple
import json


class ExpressivenessAnalyzer:
    """
    Main analyzer class that compares FOL and propositional logic
    across all dimensions (expressiveness, complexity, scalability).
    """

    def __init__(self):
        self.kb = FOLKnowledgeBase()
        self.results = {}

    def analyze_basic_rules(self, grid_sizes: List[int]) -> Dict:
        """
        Analyze basic rule encoding (adjacency, creaking, safety).

        Args:
            grid_sizes: List of grid dimensions to test

        Returns:
            Analysis results
        """
        results = {
            "rule_type": "basic_rules",
            "sizes": []
        }

        for n in grid_sizes:
            grid = WarehouseGrid(n)
            encoder = PropositionalEncoder(grid)

            # Encode all basic rules
            adj = encoder.encode_adjacency()
            creaking = encoder.encode_creaking_rule()
            safety = encoder.encode_safety_rule()

            total_sentences = encoder.count_sentences()

            results["sizes"].append({
                "grid": f"{n}×{n}",
                "locations": grid.size,
                "adjacency_sentences": adj,
                "creaking_sentences": creaking,
                "safety_sentences": safety,
                "total_sentences": total_sentences,
                "theoretical_total": 4 * n * n - 2 * n,  # 2n² - 2n for adj, n² each for creaking/safety
            })

        return results

    def analyze_cardinality_constraints(self, grid_sizes: List[int]) -> Dict:
        """
        Analyze cardinality constraint encoding (exactly one).

        Args:
            grid_sizes: List of grid dimensions to test

        Returns:
            Analysis results
        """
        results = {
            "rule_type": "cardinality_constraints",
            "constraint": "exactly_one",
            "sizes": []
        }

        for n in grid_sizes:
            pl_cost = CardinalityConstraintAnalysis.exactly_one_propositional_cost(n)
            fol_cost = CardinalityConstraintAnalysis.exactly_one_fol_cost()
            memory = CardinalityConstraintAnalysis.memory_estimate(n)

            results["sizes"].append({
                "grid": f"{n}×{n}",
                "locations": n * n,
                "propositional_sentences": pl_cost,
                "fol_sentences": fol_cost,
                "memory_estimate": memory,
                "scaling": "O(n⁴)",
            })

        return results

    def analyze_grounding(self, grid_sizes: List[int]) -> Dict:
        """
        Analyze how FOL rules ground to propositional logic.

        Args:
            grid_sizes: List of grid dimensions to test

        Returns:
            Analysis results
        """
        results = {
            "rule_type": "grounding",
            "sizes": []
        }

        for n in grid_sizes:
            grid = WarehouseGrid(n)
            grounder = FOLGrounder(self.kb, grid)
            counts = grounder.count_grounded_sentences()
            total = sum(counts.values())

            results["sizes"].append({
                "grid": f"{n}×{n}",
                "locations": grid.size,
                "fol_rules": self.kb.count_rules(),
                "grounded_sentences": total,
                "adjacency": counts.get("adjacency", 0),
                "creaking": counts.get("creaking", 0),
                "safety": counts.get("safety", 0),
                "sentences_per_rule": total / self.kb.count_rules(),
            })

        return results

    def generate_full_report(self, grid_sizes: List[int] = None):
        """
        Generate comprehensive expressiveness comparison report.

        Args:
            grid_sizes: Grid sizes to analyze (default: [3, 5, 10, 20, 50, 100])
        """
        if grid_sizes is None:
            grid_sizes = [3, 5, 10, 20, 50, 100]

        print(f"\n{'='*90}")
        print(f"PROPOSITIONAL VS FIRST-ORDER LOGIC EXPRESSIVENESS ANALYSIS")
        print(f"{'='*90}\n")

        # Section 1: Basic Rules
        print(f"\n{'='*90}")
        print(f"PART A: BASIC RULES (Adjacency, Creaking, Safety)")
        print(f"{'='*90}\n")

        basic_results = self.analyze_basic_rules(grid_sizes)

        print(f"{'Grid':<10} {'Locations':<12} {'Adjacency':<12} {'Creaking':<12} {'Safety':<12} {'Total':<12}")
        print(f"{'-'*90}")

        for size_result in basic_results["sizes"]:
            grid = size_result["grid"]
            locs = size_result["locations"]
            adj = size_result["adjacency_sentences"]
            creak = size_result["creaking_sentences"]
            safe = size_result["safety_sentences"]
            total = size_result["total_sentences"]

            print(f"{grid:<10} {locs:<12} {adj:<12} {creak:<12} {safe:<12} {total:<12}")

        print(f"\nFOL Cost: {self.kb.count_rules()} rules (constant, independent of n)")

        # Section 2: Cardinality Constraints
        print(f"\n{'='*90}")
        print(f"PART C: CARDINALITY CONSTRAINTS ('Exactly One Damaged Floor')")
        print(f"{'='*90}\n")

        card_results = self.analyze_cardinality_constraints(grid_sizes)

        print(f"{'Grid':<10} {'Locations':<12} {'Prop. Logic':<20} {'FOL':<10} {'Memory':<12}")
        print(f"{'-'*90}")

        for size_result in card_results["sizes"]:
            grid = size_result["grid"]
            locs = size_result["locations"]
            pl_cost = size_result["propositional_sentences"]
            fol_cost = size_result["fol_sentences"]
            memory = size_result["memory_estimate"]

            # Format large numbers
            if pl_cost > 1_000_000_000:
                pl_str = f"{pl_cost/1_000_000_000:.1f}B"
            elif pl_cost > 1_000_000:
                pl_str = f"{pl_cost/1_000_000:.1f}M"
            else:
                pl_str = str(pl_cost)

            print(f"{grid:<10} {locs:<12} {pl_str:<20} {fol_cost:<10} {memory:<12}")

        # Section 3: Grounding
        print(f"\n{'='*90}")
        print(f"PART B: FOL GROUNDING")
        print(f"{'='*90}\n")

        ground_results = self.analyze_grounding(grid_sizes)

        print(f"{'Grid':<10} {'Locations':<12} {'FOL Rules':<12} {'Grounded':<12} {'Per Rule':<12}")
        print(f"{'-'*90}")

        for size_result in ground_results["sizes"]:
            grid = size_result["grid"]
            locs = size_result["locations"]
            fol_rules = size_result["fol_rules"]
            grounded = size_result["grounded_sentences"]
            per_rule = size_result["sentences_per_rule"]

            print(f"{grid:<10} {locs:<12} {fol_rules:<12} {grounded:<12} {per_rule:<12.0f}")

        # Summary
        print(f"\n{'='*90}")
        print(f"KEY FINDINGS")
        print(f"{'='*90}\n")

        print("1. BASIC RULE SCALING (Adjacency, Creaking, Safety):")
        print(f"   • Propositional Logic: O(n²) sentences")
        print(f"   • First-Order Logic: {self.kb.count_rules()} sentences (constant)\n")

        print("2. CARDINALITY CONSTRAINTS ('Exactly One'):")
        print(f"   • Propositional Logic: O(n⁴) clauses")
        print(f"   • First-Order Logic: 1 formula (constant)\n")

        min_grid = grid_sizes[0]
        max_grid = grid_sizes[-1]
        min_card = CardinalityConstraintAnalysis.exactly_one_propositional_cost(min_grid)
        max_card = CardinalityConstraintAnalysis.exactly_one_propositional_cost(max_grid)

        print("3. EXPRESSIVENESS GAP:")
        print(f"   • At n={min_grid}: {min_card} vs 1 (factor of {min_card}x)")
        print(f"   • At n={max_grid}: {max_card:,} vs 1 (factor of {max_card:,}x)\n")

        print("4. PRACTICAL IMPLICATION FOR 100×100 WAREHOUSE:")
        warehouse_card = CardinalityConstraintAnalysis.exactly_one_propositional_cost(100)
        warehouse_mem = CardinalityConstraintAnalysis.memory_estimate(100)
        print(f"   • Cardinality constraint alone: {warehouse_card:,} clauses")
        print(f"   • Memory requirement: ~{warehouse_mem} (impractical)")
        print(f"   • FOL approach: 1 formula + grounding + solver (practical)")

        print(f"\n{'='*90}\n")

    def print_expressiveness_hierarchy(self):
        """Print the expressiveness hierarchy of different approaches."""
        print(f"\n{'='*80}")
        print(f"EXPRESSIVENESS HIERARCHY")
        print(f"{'='*80}\n")

        levels = [
            ("Propositional Logic", "Limited", "Boolean variables only", "✓ Tractable"),
            ("Datalog (Horn Clauses)", "Medium", "No existentials in heads", "✓ Tractable"),
            ("First-Order Logic", "Full", "Quantifiers over domain", "✗ Undecidable"),
            ("MLN (Markov Logic Networks)", "Extended", "Probabilities + FOL", "≈ Approximate"),
        ]

        for lang, expressiveness, features, decidability in levels:
            print(f"{lang:<30} | {expressiveness:<10} | {features:<30} | {decidability}")

        print(f"\n{'='*80}\n")


if __name__ == "__main__":
    analyzer = ExpressivenessAnalyzer()

    # Run full analysis
    test_sizes = [3, 5, 10, 20, 50, 100]
    analyzer.generate_full_report(test_sizes)

    # Print expressiveness hierarchy
    analyzer.print_expressiveness_hierarchy()

    # Print detailed cardinality analysis
    print("\n" + "="*80)
    print("DETAILED CARDINALITY ANALYSIS")
    print("="*80)
    CardinalityConstraintAnalysis.analyze_scaling()
    CardinalityConstraintAnalysis.practical_limits_analysis()
