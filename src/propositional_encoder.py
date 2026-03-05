"""
Propositional Logic Encoder
Converts FOL rules to explicit propositional sentences for a specific grid size.
Demonstrates the O(n²) and O(n⁴) complexity growth.
"""

from .warehouse_domain import WarehouseGrid, Location
from typing import Set, Tuple, List
import itertools


class PropositionalVariable:
    """Represents a propositional variable (atom)."""

    def __init__(self, predicate: str, location: Location):
        self.predicate = predicate
        self.location = location

    def __str__(self):
        return f"{self.predicate}({self.location})"

    def __repr__(self):
        return self.__str__()

    def __eq__(self, other):
        if not isinstance(other, PropositionalVariable):
            return False
        return self.predicate == other.predicate and self.location == other.location

    def __hash__(self):
        return hash((self.predicate, self.location.row, self.location.col))


class PropositionalSentence:
    """Represents a propositional logic sentence (clause or general formula)."""

    def __init__(self, formula: str, variables: Set[PropositionalVariable]):
        self.formula = formula
        self.variables = variables

    def __str__(self):
        return self.formula

    def __repr__(self):
        return f"Sentence({self.formula})"

    def count_variables(self) -> int:
        """Count number of propositional variables in this sentence."""
        return len(self.variables)


class PropositionalEncoder:
    """
    Encodes warehouse rules as propositional sentences.
    Tracks complexity growth as grid size increases.
    """

    def __init__(self, grid: WarehouseGrid):
        self.grid = grid
        self.sentences: List[PropositionalSentence] = []
        self.variable_count = 0

    # ========== ADJACENCY ENCODING ==========

    def encode_adjacency(self) -> int:
        """
        Encode adjacency relations as propositional facts.

        Returns:
            Number of propositions added
        """
        adjacencies = self.grid.get_adjacency()
        for loc1, loc2 in adjacencies:
            var = PropositionalVariable("Adj", loc1, loc2)
            formula = f"Adj({loc1}, {loc2})"
            sentence = PropositionalSentence(formula, {var})
            self.sentences.append(sentence)
            self.variable_count += 1

        return len(adjacencies)

    # ========== CREAKING RULE ENCODING ==========

    def encode_creaking_rule(self) -> int:
        """
        Encode creaking rule for each location:
        Creaking(loc) ↔ (Damaged(neighbor₁) ∨ Damaged(neighbor₂) ∨ ...)

        Returns:
            Number of sentences added
        """
        initial_count = len(self.sentences)

        for loc in self.grid.locations:
            neighbors = self.grid.get_neighbors(loc)

            # Build disjunction of damaged neighbors
            damaged_disjuncts = [
                f"Damaged({neighbor})" for neighbor in sorted(neighbors)
            ]

            if damaged_disjuncts:
                # Biconditional: Creaking(loc) ↔ (Damaged(n1) ∨ Damaged(n2) ∨ ...)
                # Split into two implications
                rhs = " ∨ ".join(damaged_disjuncts)
                formula_forward = f"Creaking({loc}) → ({rhs})"
                formula_backward = f"({rhs}) → Creaking({loc})"

                var_creaking = PropositionalVariable("Creaking", loc)
                var_damaged = {
                    PropositionalVariable("Damaged", n) for n in neighbors
                }

                self.sentences.append(
                    PropositionalSentence(formula_forward, var_damaged | {var_creaking})
                )
                self.sentences.append(
                    PropositionalSentence(formula_backward, var_damaged | {var_creaking})
                )
                self.variable_count += 2

        return len(self.sentences) - initial_count

    # ========== SAFETY RULE ENCODING ==========

    def encode_safety_rule(self) -> int:
        """
        Encode safety rule for each location:
        Safe(loc) ↔ (¬Damaged(loc) ∧ ¬Forklift(loc))

        Returns:
            Number of sentences added
        """
        initial_count = len(self.sentences)

        for loc in self.grid.locations:
            # Biconditional split into two implications
            formula_forward = f"Safe({loc}) → (¬Damaged({loc}) ∧ ¬Forklift({loc}))"
            formula_backward = f"(¬Damaged({loc}) ∧ ¬Forklift({loc})) → Safe({loc})"

            var_safe = PropositionalVariable("Safe", loc)
            var_damaged = PropositionalVariable("Damaged", loc)
            var_forklift = PropositionalVariable("Forklift", loc)
            vars_set = {var_safe, var_damaged, var_forklift}

            self.sentences.append(PropositionalSentence(formula_forward, vars_set))
            self.sentences.append(PropositionalSentence(formula_backward, vars_set))
            self.variable_count += 2

        return len(self.sentences) - initial_count

    # ========== CARDINALITY CONSTRAINT ENCODING ==========

    def encode_at_least_one_constraint(self, predicate: str) -> int:
        """
        Encode "at least one" constraint: P(loc₁) ∨ P(loc₂) ∨ ... ∨ P(locₙ²)

        Args:
            predicate: Predicate name (e.g., "Damaged")

        Returns:
            Number of sentences added (1)
        """
        disjuncts = [f"{predicate}({loc})" for loc in sorted(self.grid.locations)]
        formula = " ∨ ".join(disjuncts)
        variables = {PropositionalVariable(predicate, loc) for loc in self.grid.locations}
        self.sentences.append(PropositionalSentence(formula, variables))
        self.variable_count += 1
        return 1

    def encode_at_most_one_constraint(self, predicate: str) -> int:
        """
        Encode "at most one" constraint via pairwise negation:
        ¬(P(loc_i) ∧ P(loc_j)) for all i < j

        This is O(n⁴) sentences!

        Args:
            predicate: Predicate name

        Returns:
            Number of sentences added
        """
        initial_count = len(self.sentences)
        locs = sorted(self.grid.locations)

        # Generate all pairs
        for i, loc1 in enumerate(locs):
            for loc2 in locs[i + 1:]:
                # ¬(P(loc1) ∧ P(loc2)) = ¬P(loc1) ∨ ¬P(loc2)
                formula = f"¬{predicate}({loc1}) ∨ ¬{predicate}({loc2})"
                var1 = PropositionalVariable(predicate, loc1)
                var2 = PropositionalVariable(predicate, loc2)
                self.sentences.append(
                    PropositionalSentence(formula, {var1, var2})
                )
                self.variable_count += 1

        return len(self.sentences) - initial_count

    def encode_exactly_one_constraint(self, predicate: str) -> int:
        """
        Encode "exactly one" constraint: combines at_least_one and at_most_one.

        Args:
            predicate: Predicate name

        Returns:
            Number of sentences added (O(n²))
        """
        count = 0
        # At least one
        count += self.encode_at_least_one_constraint(predicate)
        # At most one (actually O(n²) sentences)
        count += self.encode_at_most_one_constraint(predicate)
        return count

    # ========== UTILITY METHODS ==========

    def get_all_sentences(self) -> List[PropositionalSentence]:
        """Get all generated propositional sentences."""
        return self.sentences

    def count_sentences(self) -> int:
        """Count total number of sentences."""
        return len(self.sentences)

    def clear(self):
        """Clear all sentences and reset counters."""
        self.sentences = []
        self.variable_count = 0

    def get_statistics(self) -> dict:
        """Get encoding statistics."""
        return {
            "grid_size": self.grid.n,
            "total_locations": self.grid.size,
            "total_sentences": len(self.sentences),
            "total_variables": self.variable_count,
            "expected_adjacency": 2 * self.grid.n * (self.grid.n - 1),
        }

    def print_statistics(self):
        """Print encoding statistics."""
        stats = self.get_statistics()
        print(f"\n{'='*60}")
        print(f"PROPOSITIONAL ENCODING STATISTICS")
        print(f"{'='*60}")
        print(f"Grid Size: {stats['grid_size']}×{stats['grid_size']}")
        print(f"Total Locations: {stats['total_locations']}")
        print(f"Total Sentences: {stats['total_sentences']}")
        print(f"Total Variables: {stats['total_variables']}")
        print(f"Expected Adjacency Pairs: {stats['expected_adjacency']}")
        print(f"{'='*60}\n")

    def print_sample_sentences(self, limit: int = 10):
        """Print first N sentences as sample."""
        print(f"\nSample Sentences (first {limit}):")
        for i, sent in enumerate(self.sentences[:limit]):
            print(f"  {i+1}. {sent}")
        if len(self.sentences) > limit:
            print(f"  ... and {len(self.sentences) - limit} more")


if __name__ == "__main__":
    print("=== Propositional Encoding Example ===\n")

    for n in [2, 3, 5]:
        print(f"\n{'#'*60}")
        print(f"Grid Size: {n}×{n}")
        print(f"{'#'*60}")

        grid = WarehouseGrid(n)
        encoder = PropositionalEncoder(grid)

        print("\nEncoding rules...")
        adj = encoder.encode_adjacency()
        print(f"  Adjacency: {adj} sentences")

        creaking = encoder.encode_creaking_rule()
        print(f"  Creaking rule: {creaking} sentences")

        safety = encoder.encode_safety_rule()
        print(f"  Safety rule: {safety} sentences")

        encoder.print_statistics()
        encoder.print_sample_sentences(limit=5)

        # Cardinality constraint
        print(f"\n{'~'*60}")
        print(f"Exactly-One Constraint Encoding (HIGH COST):")
        print(f"{'~'*60}")
        encoder2 = PropositionalEncoder(grid)
        exactly_one_cost = encoder2.encode_exactly_one_constraint("Damaged")
        print(f"  Exactly-one constraint requires: {exactly_one_cost} sentences")
        print(f"  (O(n²) = O({n}²) ≈ {n*n})")
