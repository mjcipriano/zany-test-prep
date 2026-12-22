"""Reasoning questions for AP courses that asked mostly for recall or one substitution
(docs/gap-report.md, D). Shared parts; the families are in ``ap_reason_physics.py``,
``ap_reason_econ.py`` and ``ap_reason_csp.py``.

They are registered and generated like the data questions (see ap_data.py) and carry the
tag ``reasoning``, which the courses' practice tests ask for by number.
"""
from __future__ import annotations

from .ap_data import ask as _ask

TAG = "reasoning"
SUB = "reasoning"


def ask(rng, prompt, right, wrong, why, stim=None, **kw):
    return _ask(rng, prompt, right, wrong, why, stim, tag=TAG, sub=SUB, qtype="multiple_choice", **kw)
