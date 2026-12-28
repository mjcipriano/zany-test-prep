#!/usr/bin/env python3
"""Writes test/fixtures/econ_graphs.json: one typical figure from each economics
graph family, for test/screenshots/econ_graphs_preview_test.dart to render.

    python3 tools/audit/econ_graphs_fixture.py
"""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from content_gen import econ_graphs, topics_apmacro, topics_apmicro, util  # noqa: E402
from content_gen.ap_core import Degenerate  # noqa: E402

FAMILIES = ("mg_equilibrium", "mg_shift", "mg_monopoly", "mg_ppc", "mg_externality", "mg_tax", "mg_labor",
            "mg_firm", "mg_monopoly_cost", "mg_moncomp", "mg_lorenz", "mg_lratc", "ag_adas", "ag_money", "ag_loanable",
            "ag_forex", "ag_phillips", "ag_reserves", "tm_cycle", "tm_adas_shift", "tm_production",
            "bowed_curve", "subsidy_graph", "tariff_graph", "labor_market")
FIXTURE = ROOT / "test" / "fixtures" / "econ_graphs.json"


def main():
    out = []
    util.set_option_count(5)
    for name in FAMILIES:
        fn = next(getattr(m, name) for m in (econ_graphs, topics_apmacro, topics_apmicro) if hasattr(m, name))
        for tier in ("medium", "hard"):
            for seed in range(7, 200):
                try:
                    body = fn(random.Random(seed), tier)
                except Degenerate:                              # these numbers make no question
                    continue
                if "figure" in (body["stimulus"] or {}):
                    break
            else:                                               # this tier works from a table
                continue
            right = next(c["text"] for c in body["choices"] if c["id"] == body["correct_choice"])
            out.append({"name": f"{name}_{tier}", "tier": tier, "prompt": body["prompt"], "answer": right,
                        "figure": body["stimulus"]["figure"]})
    FIXTURE.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {FIXTURE.relative_to(ROOT)}: {len(out)} figures")


if __name__ == "__main__":
    main()
