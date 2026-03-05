"""
Grounder: FOL to Propositional Logic Converter
Demonstrates how FOL rules are instantiated for a specific domain.
"""

from .warehouse_domain import WarehouseGrid, Location
from .fol_knowledge_base import FOLKnowledgeBase, FOLRule
from .propositional_encoder import PropositionalVariable, PropositionalSentence
from typing import List, Set, Dict
import re


class FOLGrounder:
    """
    Grounds first-order logic rules to propositional logic
    for a specific warehouse grid.
    """

    def __init__(self, kb: FOLKnowledgeBase, grid: WarehouseGrid):
        self.kb = kb
        self.grid = grid
        self.grounded_sentences: List[PropositionalSentence] = []

    def ground_creaking_rule(self) -> List[str]:
        """
        Ground the creaking rule:
        ∀x (Creaking(x) ↔ ∃y (Adj(x, y) ∧ Damaged(y)))

        For each location x, instantiate the rule.

        Returns:
            List of grounded sentences (strings)
        """
        sentences = []

        for loc in self.grid.locations:
            neighbors = self.grid.get_neighbors(loc)

            # Build the "exists neighbor that's damaged" part
            if neighbors:
                neighbor_damage = " ∨ ".join(
                    f"Damaged({n})" for n in sorted(neighbors)
                )
                # Biconditional split to two implications
                forward = f"Creaking({loc}) → ({neighbor_damage})"
                backward = f"({neighbor_damage}) → Creaking({loc})"
                sentences.append(forward)
                sentences.append(backward)

        return sentences

    def ground_safety_rule(self) -> List[str]:
        """
        Ground the safety rule:
        ∀x (Safe(x) ↔ (¬Damaged(x) ∧ ¬Forklift(x)))

        For each location x, instantiate the rule.

        Returns:
            List of grounded sentences (strings)
        """
        sentences = []

        for loc in self.grid.locations:
            # Safe ↔ (¬Damaged ∧ ¬Forklift) split into two implications
            forward = f"Safe({loc}) → (¬Damaged({loc}) ∧ ¬Forklift({loc}))"
            backward = f"(¬Damaged({loc}) ∧ ¬Forklift({loc})) → Safe({loc})"
            sentences.append(forward)
            sentences.append(backward)

        return sentences

    def ground_adjacency_relation(self) -> List[str]:
        """
        Ground adjacency facts:
        Adj(x, y) for all adjacent pairs.

        Returns:
            List of adjacency facts
        """
        sentences = []
        adjacencies = self.grid.get_adjacency()

        for loc1, loc2 in sorted(adjacencies):
            sentences.append(f"Adj({loc1}, {loc2})")

        return sentences

    def ground_all_rules(self) -> Dict[str, List[str]]:
        """
        Ground all FOL rules for the warehouse grid.

        Returns:
            Dictionary mapping rule names to lists of grounded sentences
        """
        grounded = {
            "adjacency": self.ground_adjacency_relation(),
            "creaking": self.ground_creaking_rule(),
            "safety": self.ground_safety_rule(),
        }
        return grounded

    def count_grounded_sentences(self) -> Dict[str, int]:
        """
        Count grounded sentences per rule.

        Returns:
            Dictionary with sentence counts
        """
        grounded = self.ground_all_rules()
        return {name: len(sentences) for name, sentences in grounded.items()}

    def print_grounding_report(self):
        """Print comprehensive grounding report."""
        print(f"\n{'='*70}")
        print(f"FOL GROUNDING REPORT FOR {self.grid}")
        print(f"{'='*70}\n")

        grounded = self.ground_all_rules()
        counts = self.count_grounded_sentences()

        total = sum(counts.values())

        print(f"FOL Rules: {self.kb.count_rules()}")
        print(f"Grid Size: {self.grid.n}×{self.grid.n} ({self.grid.size} locations)")
        print(f"Total Grounded Sentences: {total}\n")

        for rule_name, sentences in grounded.items():
            print(f"\nRule: {rule_name.upper()}")
            print(f"Grounded sentences: {len(sentences)}")

            if len(sentences) <= 5:
                for sent in sentences:
                    print(f"  • {sent}")
            else:
                # Show first 3 and last 2
                for sent in sentences[:3]:
                    print(f"  • {sent}")
                print(f"  ... ({len(sentences) - 5} more) ...")
                for sent in sentences[-2:]:
                    print(f"  • {sent}")

        print(f"\n{'='*70}\n")

    def compare_fol_vs_propositional(self):
        """Compare FOL representation vs. propositional grounding."""
        print(f"\n{'='*70}")
        print(f"FOL vs PROPOSITIONAL COMPARISON")
        print(f"{'='*70}\n")

        # FOL representation
        print("FIRST-ORDER LOGIC:")
        print("-" * 70)
        for rule in self.kb.get_all_rules():
            print(f"  {rule.name:20s} | {rule.formula}")
        print(f"\nTotal FOL Rules: {self.kb.count_rules()}")

        # Propositional grounding
        print("\n\nPROPOSITIONAL GROUNDING (for this specific grid):")
        print("-" * 70)
        counts = self.count_grounded_sentences()
        total = sum(counts.values())

        for rule_name, count in counts.items():
            print(f"  {rule_name:20s} | {count:6d} sentences")

        print(f"\nTotal Sentences: {total}")
        print(f"Sentences per FOL rule: {total / self.kb.count_rules():.0f}")

        print(f"\nObservation:")
        print(f"  • FOL: Constant {self.kb.count_rules()} rules (independent of grid size)")
        print(f"  • PL:  {total} sentences (quadratic in grid size)")
        print(f"\nFor n={self.grid.n}:")
        print(f"  • Adjacency: ~2n(n-1) = {2*self.grid.n*(self.grid.n-1)}")
        print(f"  • Creaking: ~2n²    = {2*self.grid.size}")
        print(f"  • Safety:   ~2n²    = {2*self.grid.size}")

        print(f"\n{'='*70}\n")


class CardinalityGrounder:
    """
    Specialized grounder for cardinality constraints.
    Shows the dramatic difference in FOL vs. PL for "exactly one".
    """

    def __init__(self, grid: WarehouseGrid):
        self.grid = grid

    def ground_exactly_one_fol(self) -> str:
        """
        FOL representation (1 formula):
        ∃x (Damaged(x) ∧ ∀y (Damaged(y) → y = x))

        Returns:
            The FOL formula
        """
        return "∃x (Damaged(x) ∧ ∀y (Damaged(y) → y = x))"

    def ground_exactly_one_propositional(self) -> List[str]:
        """
        Propositional grounding (O(n²) clauses):
        1. At least one: Damaged(1,1) ∨ Damaged(1,2) ∨ ... ∨ Damaged(n,n)
        2. At most one: ¬(Damaged(i,j) ∧ Damaged(i',j')) for all distinct pairs

        Returns:
            List of propositional clauses
        """
        sentences = []
        locs = sorted(self.grid.locations)

        # At least one disjunction
        at_least_one = " ∨ ".join(f"Damaged({loc})" for loc in locs)
        sentences.append(at_least_one)

        # At most one: all pairwise negations
        for i, loc1 in enumerate(locs):
            for loc2 in locs[i + 1:]:
                # ¬(Damaged(loc1) ∧ Damaged(loc2)) = ¬Damaged(loc1) ∨ ¬Damaged(loc2)
                at_most_one = f"¬Damaged({loc1}) ∨ ¬Damaged({loc2})"
                sentences.append(at_most_one)

        return sentences

    def print_comparison(self):
        """Print FOL vs. PL comparison for cardinality constraints."""
        print(f"\n{'='*70}")
        print(f"CARDINALITY CONSTRAINT: 'EXACTLY ONE DAMAGED FLOOR'")
        print(f"{'='*70}\n")

        print("FIRST-ORDER LOGIC:")
        print("-" * 70)
        fol_formula = self.ground_exactly_one_fol()
        print(f"Formula: {fol_formula}")
        print(f"Sentences needed: 1")

        print("\n\nPROPOSITIONAL LOGIC:")
        print("-" * 70)
        prop_sentences = self.ground_exactly_one_propositional()
        print(f"Sentences needed: {len(prop_sentences)}")

        # Calculate theory
        n_squared = self.grid.n * self.grid.n
        at_most_one_pairs = (n_squared * (n_squared - 1)) // 2

        print(f"\nBreakdown for {self.grid.n}×{self.grid.n} grid ({n_squared} locations):")
        print(f"  • At least one clause:   1")
        print(f"  • At most one clauses:   C({n_squared},2) = {at_most_one_pairs}")
        print(f"  • Total:                 {1 + at_most_one_pairs}")

        print(f"\nSample propositional clauses:")
        for sent in prop_sentences[:3]:
            print(f"  • {sent}")
        print(f"  ...")
        for sent in prop_sentences[-2:]:
            print(f"  • {sent}")

        print(f"\n{'='*70}\n")


if __name__ == "__main__":
    print("\n" + "⚙️  FOL GROUNDING DEMONSTRATION")

    # Test with different grid sizes
    for n in [2, 3, 5]:
        print(f"\n{'#'*70}")
        print(f"GRID SIZE: {n}×{n}")
        print(f"{'#'*70}")

        grid = WarehouseGrid(n)
        kb = FOLKnowledgeBase()
        grounder = FOLGrounder(kb, grid)

        grounder.print_grounding_report()
        grounder.compare_fol_vs_propositional()

        # Cardinality constraints
        card_grounder = CardinalityGrounder(grid)
        card_grounder.print_comparison()
