"""Hard math questions for the SAT, the PSAT/NMSQT and the PSAT 8/9 (hard_tasks.py).

The families are in ``hard_sat_algebra`` (which also holds the shared parts), ``_advanced``,
``_data`` and ``_geometry``; this module says which exam takes which. Each family joins two or
more ideas, works backward from a result, or leaves a constant to be found, as the top score
bands of the official Skills Insight list do (docs/fact-checks/hard-sat.md). A draw picks the
answer first and builds the numbers around it, and each wrong option is the result of one named
slip. ``number`` spreads the rank of the right answer among the options and turns about three
numeric questions in ten into typed ones, a fifth of the whole.

The PSAT/NMSQT takes nothing that only the SAT's column of the framework holds: no circle or radian,
no sine and cosine of complementary angles, no rational exponent, no factor of a cubic, no study.
The PSAT 8/9 takes only what its own column of the framework holds: no absolute value, no
discriminant, no equation or system without a single solution, no rational or radical equation,
no rational exponent, no graph moved, no standard deviation, no prediction from a line, no
parallel lines or similar triangles, no trigonometry, no circle, no estimate from a sample.
"""
from __future__ import annotations

import functools
import json
import re
import zlib

from .ap_core import Degenerate, retrying
from .hard_sat_advanced import (ex_linked, ex_meaning, ex_points, ex_radical, ex_rational, ex_solve, ex_units, fn_linear, fn_moved,
                                fn_rule, fn_twice, ne_dimension, ne_formula, ne_meet, ne_radical, ne_shared, ne_touch, po_factors,
                                po_identity, po_match, qu_form, qu_formula, qu_roots, qu_solutions, qu_symmetry)
from .hard_sat_algebra import (ab_check, ab_constants, ab_graph, le_constant, le_context, le_line, li_constant, li_context, li_region,
                               sy_coefficients, sy_context, sy_count, wp_pace, wp_parts, wp_tiers)
from .hard_sat_data import (da_budget, da_line, da_weighted, pb_groups, pb_overlap, pb_unknown, pr_chain, pr_joint, pr_scale, rp_chain,
                            rp_groups, rp_units, si_bounds, si_estimate, si_poll, si_samples, si_scope, sp_model, sp_points, sp_residual,
                            sp_units, st_center, st_change, st_frequency, st_mean, st_spread, tw_missing, tw_rates, tw_union)
from .hard_sat_geometry import (an_parallel, an_polygon, an_similar, an_triangle, av_border, av_equal, av_scaled, ci_chord, ci_plane,
                                ci_radians, ci_sector, rt_altitude, rt_special, rt_theorem, tr_cofunction, tr_height, tr_radian, tr_ratio)
from .hard_tasks import hard

# skill: (family, questions on the SAT, on the PSAT, on the PSAT 8/9), ...
PLAN = {
    "linear_equations": [(le_constant, 3, 2, 0), (le_line, 3, 2, 1), (le_context, 2, 2, 3)],
    "linear_inequalities": [(li_region, 2, 2, 1), (li_constant, 3, 2, 1), (li_context, 3, 2, 2)],
    "systems_of_equations": [(sy_count, 4, 2, 0), (sy_coefficients, 2, 2, 1), (sy_context, 2, 2, 3)],
    "word_problems": [(wp_pace, 4, 2, 2), (wp_parts, 2, 2, 1), (wp_tiers, 2, 2, 1)],
    "absolute_value": [(ab_constants, 3, 2, 0), (ab_check, 3, 2, 0), (ab_graph, 2, 2, 0)],
    "functions": [(fn_moved, 3, 2, 0), (fn_rule, 2, 2, 2), (fn_twice, 1, 0, 0), (fn_linear, 2, 3, 2)],
    "quadratics": [(qu_solutions, 3, 2, 0), (qu_form, 1, 1, 0), (qu_roots, 1, 1, 2), (qu_formula, 1, 1, 2), (qu_symmetry, 2, 2, 2)],
    "exponents_radicals": [(ex_linked, 1, 1, 1), (ex_solve, 2, 2, 1), (ex_rational, 3, 0, 0), (ex_radical, 2, 1, 0)],
    "polynomials": [(po_match, 3, 3, 2), (po_factors, 3, 0, 0), (po_identity, 2, 3, 2)],
    "nonlinear_equations": [(ne_touch, 2, 1, 0), (ne_meet, 1, 1, 2), (ne_radical, 2, 1, 0), (ne_shared, 1, 1, 0), (ne_formula, 2, 1, 0), (ne_dimension, 0, 1, 2)],
    "exponential": [(ex_units, 3, 2, 0), (ex_points, 4, 3, 3), (ex_meaning, 1, 1, 1)],
    "ratios_percentages_units": [(rp_chain, 3, 2, 2), (rp_units, 3, 2, 1), (rp_groups, 2, 2, 1)],
    "proportions": [(pr_joint, 3, 2, 2), (pr_scale, 3, 2, 0), (pr_chain, 2, 2, 2)],
    "data_analysis": [(da_weighted, 3, 2, 1), (da_budget, 2, 2, 1), (da_line, 3, 2, 2)],
    "statistics": [(st_mean, 3, 2, 1), (st_change, 1, 1, 1), (st_frequency, 2, 2, 1), (st_spread, 2, 1, 0), (st_center, 0, 0, 1)],
    "probability": [(pb_unknown, 3, 2, 2), (pb_groups, 3, 2, 1), (pb_overlap, 2, 2, 1)],
    "two_way_tables": [(tw_missing, 3, 2, 2), (tw_union, 3, 2, 1), (tw_rates, 2, 2, 1)],
    "scatterplots": [(sp_units, 1, 1, 2), (sp_residual, 2, 2, 0), (sp_points, 3, 2, 2), (sp_model, 2, 1, 0)],
    # The PSAT has estimates from a sample and no claims from studies (the plain reading of a margin of
    # error, which the papers disagree on, is in psat_math.py).
    "statistical_inference": [(si_poll, 2, 0, 0), (si_scope, 3, 0, 0), (si_samples, 1, 0, 0), (si_bounds, 2, 0, 0), (si_estimate, 0, 6, 0)],
    "area_volume": [(av_equal, 4, 2, 0), (av_scaled, 2, 2, 2), (av_border, 2, 2, 2)],
    # The framework gives circles to the SAT alone.
    "circles": [(ci_plane, 4, 0, 0), (ci_radians, 2, 0, 0), (ci_chord, 2, 0, 0)],
    "right_triangles": [(rt_theorem, 3, 2, 4), (rt_special, 3, 2, 0), (rt_altitude, 2, 2, 0)],
    "trigonometry": [(tr_cofunction, 2, 0, 0), (tr_ratio, 3, 4, 0), (tr_height, 1, 2, 0), (tr_radian, 2, 0, 0)],
    "angles_polygons": [(an_parallel, 2, 1, 0), (an_triangle, 3, 2, 4), (an_similar, 2, 2, 0), (an_polygon, 1, 1, 0)],
}


# Wording that the PSAT 8/9 leaves out: graphs and functions that are moved, systems without a solution.
MOVED = re.compile(r"translated|no solution|= f\(x [+−] \d+\) for all")


def varied(fn, share, leave_out=None):
    """The family, choosing among eight draws the one whose wording is least like the ones it has
    already given on this random stream, so that an exam's few questions show its different
    structures. What was given is kept on the stream itself: every build starts afresh.
    Exam number ``share`` takes only a third of all possible questions, by checksum, so that no
    two of the three exams can hold the same one."""
    def ours(b):
        mark = zlib.crc32((b["prompt"] + json.dumps(b.get("stimulus"), sort_keys=True)).encode())
        return mark % 3 == share and not (leave_out and leave_out.search(b["prompt"]))

    @functools.wraps(fn)
    def family(rng, d):
        given = rng.__dict__.setdefault("given", {}).setdefault(fn.__name__, [])
        draws = [b for b in (fn(rng, d) for _ in range(24)) if ours(b)][:8]
        if not draws:
            raise Degenerate("nothing for this exam among these draws")
        sets = [set(re.findall(r"[a-z]{2,}", b["prompt"].lower())) for b in draws]
        like = [max((len(s & g) / len(s | g) for g in given), default=0) for s in sets]
        best = like.index(min(like))
        given.append(sets[best])
        return draws[best]
    return family


for _column, _exam in enumerate(("sat", "psat", "psat89"), 1):
    hard(_exam, *((skill, varied(retrying(row[0]), _column - 1, MOVED if _exam == "psat89" else None), row[_column]) for skill, rows in PLAN.items() for row in rows if row[_column]))
