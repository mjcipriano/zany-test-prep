"""Every key of the SAT suite's computed math types (math_gen, math_extra, suite_math), worked out again
from the question alone by ``suite_math_solver.py`` and ``suite_graph_solver.py``, and no second right option. ``SUITE_MATH_DRAWS=300``
runs more draws of each type and tier than CI does."""
import os
import random
import unittest

from tools.tests import helpers  # noqa: F401  (puts tools/ on the path)
from content_gen import math_extra, math_gen, registry, suite_math
from tools.tests import suite_graph_solver  # noqa: F401  (adds the solvers of suite_math)
from tools.tests import suite_math_solver as solver

DRAWS = int(os.environ.get("SUITE_MATH_DRAWS", 8))
# solved at every tier by tools/audit/solvers.py, which automated_checks.py runs on every question
AUDITED = {"ex_evaluate", "ex_rules", "fn_compose_transform", "le_both_sides", "le_distribute", "le_fraction_eq", "le_gridin",
           "le_two_step", "li_not_solution", "li_solution_set", "poly_add_sub", "q_projectile"}


class SuiteMathKeys(unittest.TestCase):
    def families(self):
        for module in (math_gen, math_extra, suite_math):
            for tiers in module.FAMILIES.values():
                for tier, fns in tiers.items():
                    for fn in fns:
                        if fn.__module__ == module.__name__:
                            yield fn, tier

    def test_every_type_has_a_solver(self):
        self.assertEqual({fn.__name__ for fn, _ in self.families()} - set(solver.SOLVE), AUDITED)

    def test_keys(self):
        for fn, tier in self.families():
            if fn.__name__ in AUDITED:
                continue
            rng = random.Random(f"{fn.__name__}/{tier}")
            for _ in range(DRAWS):
                q = registry.run_family(fn, rng, tier)
                with self.subTest(family=fn.__name__, tier=tier, prompt=q["prompt"]):
                    self.assertIsNone(solver.fault(q))


if __name__ == "__main__":
    unittest.main()
