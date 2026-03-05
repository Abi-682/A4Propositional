"""
First-Order Logic Knowledge Base Representation
Defines FOL rules for warehouse reasoning, independent of grid size.
"""

from dataclasses import dataclass
from typing import List, Dict, Any
from enum import Enum


class PredicateType(Enum):
    """Types of predicates in the warehouse domain."""
    DAMAGED = "Damaged"           # Damaged(x): location x has damaged floor
    FORKLIFT = "Forklift"         # Forklift(x): forklift present at x
    CREAKING = "Creaking"         # Creaking(x): floor creaks at x
    SAFE = "Safe"                 # Safe(x): location x is safe
    ADJACENT = "Adj"              # Adj(x, y): locations x and y are adjacent


@dataclass
class FOLRule:
    """Represents a single FOL rule/formula."""
    name: str
    formula: str
    description: str
    universal_vars: List[str] = None
    existential_vars: List[str] = None

    def __post_init__(self):
        if self.universal_vars is None:
            self.universal_vars = []
        if self.existential_vars is None:
            self.existential_vars = []

    def __str__(self):
        return f"Rule({self.name}): {self.formula}"


class FOLKnowledgeBase:
    """
    FOL Knowledge base for warehouse reasoning.
    Rules are domain-size independent.
    """

    def __init__(self):
        self.rules: Dict[str, FOLRule] = {}
        self._initialize_rules()

    def _initialize_rules(self):
        """Initialize the warehouse FOL rules."""

        # Rule 1: Adjacency (built-in relation, actual ground facts added separately)
        self.rules["adjacency"] = FOLRule(
            name="adjacency",
            formula="Adj(x, y)",
            description="x and y are adjacent locations (ground facts)",
            universal_vars=[],
            existential_vars=[]
        )

        # Rule 2: Creaking definition
        self.rules["creaking"] = FOLRule(
            name="creaking",
            formula="∀x (Creaking(x) ↔ ∃y (Adj(x, y) ∧ Damaged(y)))",
            description="Location x creaks iff there's a damaged location adjacent to x",
            universal_vars=["x"],
            existential_vars=["y"]
        )

        # Rule 3: Safety definition
        self.rules["safety"] = FOLRule(
            name="safety",
            formula="∀x (Safe(x) ↔ (¬Damaged(x) ∧ ¬Forklift(x)))",
            description="Location x is safe iff it has no damage and no forklift",
            universal_vars=["x"],
            existential_vars=[]
        )

        # Rule 4: Exactly one damaged section
        self.rules["exactly_one_damaged"] = FOLRule(
            name="exactly_one_damaged",
            formula="∃x (Damaged(x) ∧ ∀y (Damaged(y) → y = x))",
            description="Exactly one location is damaged",
            universal_vars=["y"],
            existential_vars=["x"]
        )

        # Rule 5: At least one creaking (consequence of adjacent damage)
        self.rules["at_least_one_creaking"] = FOLRule(
            name="at_least_one_creaking",
            formula="∃x (Creaking(x))",
            description="At least one location is creaking",
            universal_vars=[],
            existential_vars=["x"]
        )

    def get_rule(self, name: str) -> FOLRule:
        """Retrieve a rule by name."""
        return self.rules.get(name)

    def get_all_rules(self) -> List[FOLRule]:
        """Get all FOL rules."""
        return list(self.rules.values())

    def count_rules(self) -> int:
        """Count the number of FOL rules (constant, independent of n)."""
        return len(self.rules)

    def get_rules_with_universal_quantification(self) -> List[FOLRule]:
        """Get rules that have universal quantification."""
        return [r for r in self.get_all_rules() if r.universal_vars]

    def get_rules_with_existential_quantification(self) -> List[FOLRule]:
        """Get rules that have existential quantification."""
        return [r for r in self.get_all_rules() if r.existential_vars]

    def describe(self):
        """Print human-readable description of the knowledge base."""
        print("=" * 70)
        print("FIRST-ORDER LOGIC KNOWLEDGE BASE FOR WAREHOUSE REASONING")
        print("=" * 70)
        print(f"\nTotal Rules: {self.count_rules()} (Independent of warehouse size n)\n")

        for rule in self.get_all_rules():
            print(f"Rule: {rule.name.upper()}")
            print(f"Formula: {rule.formula}")
            print(f"Description: {rule.description}")
            if rule.universal_vars:
                print(f"Universal variables: {rule.universal_vars}")
            if rule.existential_vars:
                print(f"Existential variables: {rule.existential_vars}")
            print()


class FOLCardinalityConstraint:
    """
    Represents FOL formulations of cardinality constraints.
    Used to demonstrate expressiveness differences.
    """

    @staticmethod
    def exactly_one(predicate: str, variable: str = "x") -> str:
        """
        FOL formula: Exactly one element satisfies the predicate.

        Args:
            predicate: Predicate name (e.g., "Damaged")
            variable: Variable name (default "x")

        Returns:
            FOL formula string
        """
        return (f"∃{variable} ({predicate}({variable}) ∧ "
                f"∀y ({predicate}(y) → y = {variable}))")

    @staticmethod
    def at_least_k(predicate: str, k: int) -> str:
        """
        FOL formula: At least k elements satisfy the predicate.

        Args:
            predicate: Predicate name
            k: Minimum count

        Returns:
            FOL formula (using distinct variables x1, x2, ..., xk)
        """
        vars_list = [f"x{i}" for i in range(1, k + 1)]
        predicates = " ∧ ".join(f"{predicate}({var})" for var in vars_list)
        distinctness = " ∧ ".join(
            f"{vars_list[i]} ≠ {vars_list[j]}"
            for i in range(len(vars_list))
            for j in range(i + 1, len(vars_list))
        )
        return f"∃{','.join(vars_list)} ({predicates} ∧ {distinctness})"

    @staticmethod
    def at_most_k(predicate: str, k: int, domain_var: str = "x") -> str:
        """
        FOL formula: At most k elements satisfy the predicate.

        Args:
            predicate: Predicate name
            k: Maximum count
            domain_var: Universal quantifier variable

        Returns:
            FOL formula (negation of "at least k+1")
        """
        return f"¬({FOLCardinalityConstraint.at_least_k(predicate, k + 1)})"


if __name__ == "__main__":
    print("=== FOL Knowledge Base Example ===\n")

    kb = FOLKnowledgeBase()
    kb.describe()

    print("\n=== Cardinality Constraint Examples ===\n")
    print("Exactly one damaged floor:")
    print(FOLCardinalityConstraint.exactly_one("Damaged"))
    print()

    print("At least 3 creaking locations:")
    print(FOLCardinalityConstraint.at_least_k("Creaking", 3))
    print()

    print("At most 2 forklifts:")
    print(FOLCardinalityConstraint.at_most_k("Forklift", 2))
