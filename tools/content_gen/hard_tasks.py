"""Questions for the hard tier that take several steps or a choice of method (docs/gap-report.md, B).

Families live in ``hard_<group>.py`` (listed in ``ap_data.HARD``) and are registered with
``hard(exam_id, (skill, family, count), ...)``. They are generated like the data questions
(ap_data.py): after everything else, from a random stream of their own, only at the hard
tier, with the tag ``multistep``, which practice tests ask for by number.
"""
from __future__ import annotations

from .ap_data import ask as _ask, course
from .math_gen import _spr_num
from .util import fits_field

TAG = "multistep"
SUB = "multistep"


def ask(rng, prompt, right, wrong, why, stim=None, **kw):
    """Four options from the right answer and at least three ``(wrong, note)`` pairs. Numeric
    options are spread by rank unless ``rank=False``. See ap_data.ask."""
    kw.setdefault("est", 120)
    return _ask(rng, prompt, right, wrong, why, stim, tag=TAG, sub=SUB, qtype="multi_step_math" if stim is None else "data_interpretation", **kw)


def typed(prompt, value, why, stim=None, *, tags=(), est=120, mistakes=()):
    """The same kind of question with a typed answer (for the SAT suite; the ACT has
    none). ``value`` is an int or a Fraction; a fraction that ends also
    accepts its decimal, as in the other typed families (math_gen._spr_num), when that fits
    the answer field. ``mistakes`` holds (value, note) for wrong answers a student may type."""
    body = _spr_num(prompt, value, subskill=SUB, explanation=why, est=est, tags=[TAG, *tags], stimulus=stim,
                    mistakes=[(int(v) if v.denominator == 1 else float(v), note) for v, note in mistakes])
    body["answer"]["accepted"] = [t for t in body["answer"]["accepted"] if fits_field(t)]
    return body


def hard(exam_id, *rows):
    for skill, fn, count in rows:
        fn.sub = SUB
        course(exam_id, (skill, fn, {"hard": count}))
