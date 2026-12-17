#!/usr/bin/env python3
"""The graph-reading families of AP Calculus AB/BC and AP Precalculus.

    python3 tools/audit/math_graphs.py stress [--draws 300] [--family NAME]
    python3 tools/audit/math_graphs.py fixture      # writes test/fixtures/math_graphs.json
    python3 tools/audit/math_graphs.py show NAME [tier] [seed]

``stress`` draws every family on every tier and reports, per family and tier:
bodies with other than four distinct choices, figures the validator rejects,
pairs of different questions that the validator's near-duplicate check could
not tell apart (``clash``: their figures differ only after the 160 characters it reads),
the number of distinct right answers and of distinct figures, how often the
right answer is the longest or the shortest choice, and (where all four
choices are numbers) how often it is the smallest or the largest. ``fixture``
writes one typical question's figure per family for the preview test
``test/screenshots/math_graphs_preview_test.dart``.
"""
from __future__ import annotations

import argparse
import collections
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from content_gen import figures, registry, util  # noqa: E402

TIERS = ("easy", "medium", "hard")
FIXTURE = ROOT / "test" / "fixtures" / "math_graphs.json"


def families():
    """name -> function, for every graph family of the three courses."""
    out = {}
    for mod_name in ("calc_graphs", "precalc_graphs"):
        try:
            mod = __import__(f"content_gen.{mod_name}", fromlist=["GRAPH_FAMILIES"])
        except ImportError:
            continue
        for fn in mod.GRAPH_FAMILIES:
            out[registry.family_name(fn)] = fn
    return out


def right_of(body):
    return next(c["text"] for c in body["choices"] if c["id"] == body["correct_choice"])


def _number(text):
    t = text.replace("−", "-").replace(",", "")
    try:
        return float(t)
    except ValueError:
        return None


def validator_signature(body):
    """What tools/validate_content.py compares to find near-duplicates: the
    prompt, the choices and the first 160 characters of the figure."""
    norm = lambda t: re.sub(r"\s+", " ", re.sub(r"[^a-z0-9+\-/]+", " ", t.lower().replace("−", "-").replace("–", "-"))).strip()
    fig = (body.get("stimulus") or {}).get("figure")
    return "|".join([norm(body["prompt"])] + sorted(norm(c["text"]) for c in body["choices"])
                    + [norm(json.dumps(fig, sort_keys=True))[:160]])


def stress_one(fn, tier, draws, seed=11):
    rng = random.Random(seed)
    util.set_option_count(4)
    row = collections.Counter()
    answers, figs, prompts = set(), set(), set()
    sigs = collections.defaultdict(set)
    for _ in range(draws):
        body = registry.run_family(fn, rng, tier)
        texts = [c["text"] for c in body["choices"]]
        if len(texts) != 4 or len(set(texts)) != 4:
            row["bad_choices"] += 1
        fig = (body.get("stimulus") or {}).get("figure")
        if not fig or figures.validate(fig):
            row["bad_figures"] += 1
        right = right_of(body)
        answers.add(right)
        figs.add(json.dumps(fig, sort_keys=True))
        prompts.add(body["prompt"])
        sigs[validator_signature(body)].add(json.dumps([fig, right], sort_keys=True))
        lens = [len(t) for t in texts]
        if len(right) == max(lens):
            row["longest"] += 1 / lens.count(max(lens))
        if len(right) == min(lens):
            row["shortest"] += 1 / lens.count(min(lens))
        nums = [_number(t) for t in texts]
        if None not in nums and len(set(nums)) == 4:
            row["numeric"] += 1
            row["low"] += _number(right) == min(nums)
            row["high"] += _number(right) == max(nums)
    return {"bad_choices": row["bad_choices"], "bad_figures": row["bad_figures"], "answers": len(answers),
            "clash": sum(1 for v in sigs.values() if len(v) > 1),
            "figures": len(figs), "prompts": len(prompts), "longest": row["longest"] / draws,
            "shortest": row["shortest"] / draws, "numeric": row["numeric"],
            "low": row["low"] / row["numeric"] if row["numeric"] else None,
            "high": row["high"] / row["numeric"] if row["numeric"] else None}


def stress(draws, only=None):
    bad = 0
    print(f"{'family':24}{'tier':8}{'bad':>4}{'clash':>6}{'figs':>5}{'ans':>5}{'long':>6}{'short':>6}{'num':>5}{'low':>6}{'high':>6}")
    for name, fn in families().items():
        if only and name != only:
            continue
        for tier in TIERS:
            r = stress_one(fn, tier, draws)
            bad += r["bad_choices"] + r["bad_figures"] + r["clash"]
            f = lambda v: "   -" if v is None else f"{v:.2f}"
            print(f"{name:24}{tier:8}{r['bad_choices'] + r['bad_figures']:>4}{r['clash']:>6}{r['figures']:>5}{r['answers']:>5}"
                  f"{r['longest']:>6.2f}{r['shortest']:>6.2f}{r['numeric']:>5}{f(r['low']):>6}{f(r['high']):>6}")
    return bad


def typical(fn, tier="medium", seed=7):
    util.set_option_count(4)
    return registry.run_family(fn, random.Random(seed), tier)


# The tier whose figure shows most of what a family can draw (the medium tier
# where not listed), for the preview pictures.
PREVIEW_TIER = {"gp_polar_curve": "hard", "pg_exp_log": "hard", "gt_mvt_graph": "medium", "gi_ftc_area": "hard",
                "ga_fprime_extrema": "hard", "gd_differentiable": "hard", "pg_avg_rate": "hard", "pg_poly_zeros": "hard",
                "pg_model_fit": "easy", "gb_logistic": "easy", "gp_parametric": "medium"}


def fixture():
    """One figure per family (a fixed seed), with the question it belongs to
    so that a reviewer can judge the picture against what is asked of it."""
    out = []
    for name, fn in families().items():
        tier = PREVIEW_TIER.get(name, "medium")
        body = typical(fn, tier, 7)
        out.append({"name": name, "tier": tier, "prompt": body["prompt"], "answer": right_of(body),
                    "figure": body["stimulus"]["figure"]})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["stress", "fixture", "show"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--draws", type=int, default=300)
    ap.add_argument("--family")
    a = ap.parse_args(argv)
    if a.command == "stress":
        return 1 if stress(a.draws, a.family) else 0
    if a.command == "fixture":
        FIXTURE.write_text(json.dumps(fixture(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {FIXTURE.relative_to(ROOT)}: {len(fixture())} figures")
        return 0
    fn = families()[a.args[0]]
    body = typical(fn, a.args[1] if len(a.args) > 1 else "medium", int(a.args[2]) if len(a.args) > 2 else 7)
    print(json.dumps(body, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
