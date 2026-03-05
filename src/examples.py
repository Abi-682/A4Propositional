"""
Example Demonstrations
Concrete examples showing the expressiveness gap across different scenarios.
"""

from .warehouse_domain import WarehouseGrid, WarehouseState, Location
from .fol_knowledge_base import FOLKnowledgeBase, FOLCardinalityConstraint
from .propositional_encoder import PropositionalEncoder
from .grounder import FOLGrounder, CardinalityGrounder
from .cardinality_constraint import CardinalityConstraintAnalysis
from .analysis_and_comparison import ExpressivenessAnalyzer


def example_part_a_propositional_encoding():
    """Example for Part A: Propositional Encoding Cost."""
    print("\n" + "="*80)
    print("PART A: PROPOSITIONAL ENCODING COST")
    print("="*80 + "\n")

    print("Cost Analysis for nxn Warehouse Grid:\n")

    for n in [3, 5, 10, 20, 50, 100]:
        grid = WarehouseGrid(n)
        encoder = PropositionalEncoder(grid)

        # Encode basic rules
        adj = encoder.encode_adjacency()
        creaking = encoder.encode_creaking_rule()
        safety = encoder.encode_safety_rule()
        total = encoder.count_sentences()

        # Theoretical formulas
        theoretical_total = 4 * n * n - 2 * n

        print(f"Grid {n}×{n} ({n*n:>5d} locations):")
        print(f"  Adjacency:    {adj:>8d}  (expected: {2*n*(n-1)})")
        print(f"  Creaking:     {creaking:>8d}  (expected: {2*n*n})")
        print(f"  Safety:       {safety:>8d}  (expected: {2*n*n})")
        print(f"  ───────────────────────")
        print(f"  Total:        {total:>8d}  (theoretical: {theoretical_total})")
        print()

    print("OBSERVATION: Complexity grows as O(n²)")
    print("  At n=100: ~39,800 sentences needed")
    print("  This is manageable but shows quadratic scaling\n")


def example_part_b_fol_comparison():
    """Example for Part B: FOL Comparison."""
    print("\n" + "="*80)
    print("PART B: FIRST-ORDER LOGIC COMPARISON")
    print("="*80 + "\n")

    kb = FOLKnowledgeBase()

    print("FOL Knowledge Base (Grid-Size Independent):\n")
    kb.describe()

    print("KEY OBSERVATION:")
    print(f"  • FOL uses {kb.count_rules()} rules")
    print("  • These rules apply to ANY grid size n")
    print("  • Complexity: O(1) - independent of grid\n")

    # Comparison table
    print("Scaling Comparison:\n")
    print(f"{'Grid Size':<12} {'Propositional':<20} {'First-Order':<15}")
    print("-" * 47)

    for n in [3, 10, 50, 100]:
        prop_sentences = 4 * n * n - 2 * n
        fol_sentences = kb.count_rules()
        print(f"{n}×{n}:<12} {prop_sentences:<20} {fol_sentences:<15}")

    print()


def example_part_c_cardinality_constraint():
    """Example for Part C: Cardinality Constraint Challenge."""
    print("\n" + "="*80)
    print("PART C: CARDINALITY CONSTRAINT - 'EXACTLY ONE DAMAGED'")
    print("="*80 + "\n")

    print("Statement: 'There is exactly one damaged floor section.'\n")

    # FOL representation
    print("FOL REPRESENTATION:")
    print("-" * 80)
    fol_formula = FOLCardinalityConstraint.exactly_one("Damaged")
    print(f"Formula: {fol_formula}")
    print(f"Sentences: 1 (constant, independent of grid size)\n")

    # Propositional representation for 3×3
    print("PROPOSITIONAL REPRESENTATION (3×3 Grid):")
    print("-" * 80)

    grid = WarehouseGrid(3)
    card_grounder = CardinalityGrounder(grid)

    fol_sent = card_grounder.ground_exactly_one_fol()
    prop_sents = card_grounder.ground_exactly_one_propositional()

    print(f"Total sentences: {len(prop_sents)}")
    print(f"  • At least one clause: 1")
    print(f"  • At most one clauses: {len(prop_sents) - 1}")
    print(f"\nSample propositions:")
    print("  At least one:")
    print(f"    {prop_sents[0]}")
    print(f"\n  At most one (pairwise negations):")
    for i in range(min(3, len(prop_sents) - 1)):
        print(f"    {prop_sents[i+1]}")
    if len(prop_sents) > 4:
        print(f"    ... ({len(prop_sents) - 4} more) ...")

    print()

    # Scaling analysis
    print("COMPLEXITY SCALING:\n")
    print(f"{'Grid Size':<12} {'Propositional':<20} {'FOL':<10} {'Factor':<15}")
    print("-" * 57)

    for n in [3, 5, 10, 20, 50, 100]:
        prop_cost = CardinalityConstraintAnalysis.exactly_one_propositional_cost(n)
        fol_cost = CardinalityConstraintAnalysis.exactly_one_fol_cost()
        factor = prop_cost // fol_cost if fol_cost > 0 else 0

        if prop_cost > 1_000_000:
            prop_str = f"{prop_cost/1_000_000:.1f}M"
        elif prop_cost > 1_000:
            prop_str = f"{prop_cost/1_000:.1f}K"
        else:
            prop_str = str(prop_cost)

        print(f"{n}×{n}:<12} {prop_str:<20} {fol_cost:<10} {factor:>14,}x")

    print("\nOBSERVATION: O(n⁴) blowup in propositional logic!")
    print("  At n=100: 500 billion clauses needed!")
    print()


def example_part_d_100x100_warehouse():
    """Example for Part D: 100×100 Warehouse Case Study."""
    print("\n" + "="*80)
    print("PART D: PRACTICAL IMPLICATIONS - 100×100 WAREHOUSE")
    print("="*80 + "\n")

    n = 100
    grid = WarehouseGrid(n)

    print(f"Warehouse Specification: {n}×{n} grid with {n*n:,} locations\n")

    # 1. Is propositional encoding practical?
    print("1. PROPOSITIONAL ENCODING PRACTICALITY:")
    print("-" * 80)

    encoder = PropositionalEncoder(grid)
    adj = encoder.encode_adjacency()
    creaking = encoder.encode_creaking_rule()
    safety = encoder.encode_safety_rule()
    basic_total = adj + creaking + safety

    card_cost = CardinalityConstraintAnalysis.exactly_one_propositional_cost(n)

    print(f"Basic rules (adjacency, creaking, safety):")
    print(f"  ✓ {basic_total:,} sentences (manageable)")
    print(f"\nCardinality constraint ('exactly one damaged'):")
    print(f"  ✗ {card_cost:,} clauses (impractical!)")
    print(f"  ✗ Memory: ~{CardinalityConstraintAnalysis.memory_estimate(n)}")
    print(f"\nConclusion: Propositional encoding is IMPRACTICAL at this scale")
    print(f"  SAT solvers cannot handle {card_cost:,} clauses")
    print(f"  Storage alone would require terabytes of disk\n")

    # 2. FOL + Restrictions
    print("\n2. RESTRICTIONS ON FOL FOR TRACTABILITY:")
    print("-" * 80)

    restrictions = [
        ("Datalog (Horn Clauses)", "✓ Forward chaining", "Polynomial time", "Limited expressiveness"),
        ("Bounded Quantification", "✓ Explicit domains", "Feasible inference", "Must ground for size"),
        ("CLP(FD)", "✓ Constraint propagation", "Efficient search", "Specific to FD"),
        ("SMT Solvers", "✓ Rich theories", "Fast for QF logic", "Best practicality"),
    ]

    for approach, technique, complexity, notes in restrictions:
        print(f"\n{approach}:")
        print(f"  • {technique}")
        print(f"  • Complexity: {complexity}")
        print(f"  • Note: {notes}")

    print()

    # 3. Hybrid approach
    print("\n3. RECOMMENDED HYBRID APPROACH:")
    print("-" * 80)

    print("""
Architecture:

  ┌─────────────┐
  │ FOL Rules   │  ∀x (Creaking(x) ↔ ∃y (Adj(x,y) ∧ Damaged(y)))
  │ (3 rules)   │  ∀x (Safe(x) ↔ ¬Damaged(x) ∧ ¬Forklift(x))
  │             │  ∃x (Damaged(x) ∧ ∀y (Damaged(y) → y = x))
  └──────┬──────┘
         │ [Ground for 100×100]
         ↓
  ┌─────────────────────────────────┐
  │ Grounded Rules (~40,000 clauses)│
  │ + Cardinality via CLP(FD)       │
  │ (NOT explicit O(n⁴) clauses)   │
  └──────┬──────────────────────────┘
         │ [Translate to SMT/CLP]
         ↓
  ┌─────────────────────────────────┐
  │ Solver (Z3, SWI-Prolog, etc.)  │
  │ • Constraint propagation        │
  │ • Efficient search              │
  │ • Handles cardinality natively  │
  └─────────────────────────────────┘

Implementation Pattern:
  1. Write rules in FOL (once, grid-independent)
  2. Use grounder to instantiate for 100×100
  3. For cardinality: Use solver's native constraint (sum = 1)
  4. Leverage solver's optimization, not explicit enumeration

Benefits:
  ✓ FOL elegance (3 rules for any grid size)
  ✓ Grounding is automatic
  ✓ Cardinality handled by solver, not by enumeration
  ✓ Practical and scalable up to n=1000+
    """)

    print()


def main():
    """Run all examples."""
    print("\n" + "="*80)
    print("PROPOSITIONAL VS FIRST-ORDER LOGIC: COMPREHENSIVE EXAMPLES")
    print("="*80)

    # Run examples
    example_part_a_propositional_encoding()
    example_part_b_fol_comparison()
    example_part_c_cardinality_constraint()
    example_part_d_100x100_warehouse()

    # Full analysis
    print("\n" + "="*80)
    print("FULL EXPRESSIVENESS ANALYSIS")
    print("="*80)

    analyzer = ExpressivenessAnalyzer()
    analyzer.generate_full_report([3, 5, 10, 20, 50, 100])


if __name__ == "__main__":
    main()
