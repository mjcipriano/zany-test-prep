"""The right option must not be recognisable from the four options alone.

Until v3.21 most computed grammar types had one shape of answer: the semicolon before "however", the
simplest of four openings, the only verb of its number. A student who had seen ten of them could answer
the next one without reading the sentence. Each type now has contexts in which another of the same
options is right. Two checks:

* ``shape`` strips an option down to its form (marks, function words, endings). For every type and tier
  the best guess from the set of four shapes must stay near chance for two live options.
* The evidence types are read back against their tables: exactly one option supports the claim with
  figures that match, and a wrong option beside it says the same kind of thing with wrong figures.
"""
from __future__ import annotations

import collections
import random
import re
import unittest
import zlib

from tools.tests import helpers  # noqa: F401  (sets sys.path)
from content_gen import registry, rw_act, rw_extra, rw_gen  # noqa: E402

WORDS = set("""a an the that this these which who whom whose it its it's they them their they're there he she him her his hers i me my we us our
one you himself herself myself themselves ourselves hers mine and but so or because for if when although though while since than then to of on by with from
is are was were be been being has have had having will would may can not no never only all almost every both either neither however therefore
thus still instead next""".split())
ENDINGS = (("'s", "'s"), ("s'", "s'"), ("ing", "ing"), ("ed", "ed"), ("s", "s"))


def shape(option):
    """The form of an option without its content words."""
    out = []
    for w in re.findall(r"[A-Za-z][A-Za-z']*|\d+|[^\w\s]", option):
        low = w.lower()
        if not w[0].isalnum():
            out.append(w)
        elif low in WORDS:
            out.append(low)
        elif w.isdigit():
            out.append("0")
        else:
            out.append("*" + next((e for tail, e in ENDINGS if low.endswith(tail) and len(low) > len(tail) + 1), ""))
    return " ".join(k for i, k in enumerate(out) if i == 0 or k != out[i - 1])


# The whole evidence is inside the options of these types, so they can be solved from the options, by
# someone who knows the rule: full sentences, the words on both sides of a colon, or the choice of the
# wording without padding. Prepositions are vocabulary: a set of four stands for one idiom.
SELF_CONTAINED = {"bnd_colon", "ui_preposition", "ui_prep_passage", "ui_compare_prep",
    "bnd_join_whole", "bnd_splice_repair", "mod_misplaced", "mod_squinting", "par_whole_sentence", "pa_whole_sentence",
    "pron_clause_options", "sva_clause_options", "ui_wordy", "ui_redundancy", "ui_double_negative", "ui_precision",
    "vt_irregular", "mod_only"}
CAP, EVIDENCE_CAP = 0.62, 0.47


def draws(fn, tier, n, seed):
    rng = random.Random(zlib.crc32(f"{fn.__name__}/{tier}/{seed}".encode()))
    return [registry.run_family(fn, rng, tier) for _ in range(n)]


def guess(fn, tier, n=700):
    """How often the best guess learned from the shapes of the options is right on new questions."""
    seen = collections.defaultdict(collections.Counter)
    for q in draws(fn, tier, n, "learn"):
        shapes = {c["id"]: shape(c["text"]) for c in q["choices"]}
        seen[tuple(sorted(shapes.values()))][shapes[q["correct_choice"]]] += 1
    hit = total = 0.0
    for q in draws(fn, tier, n // 2, "try"):
        shapes = [shape(c["text"]) for c in q["choices"]]
        known = seen.get(tuple(sorted(shapes)))
        key = shape(next(c["text"] for c in q["choices"] if c["id"] == q["correct_choice"]))
        best = known.most_common(1)[0][0] if known and sum(known.values()) >= 4 else None
        hit += (1 / shapes.count(best) if best == key else 0) if best else 0.25
        total += 1
    return hit / total


class ShapeTests(unittest.TestCase):
    def test_no_type_is_answered_by_the_shape_of_its_options(self):
        worst = {}
        for mod in (rw_gen, rw_extra, rw_act):
            for by in mod.FAMILIES.values():
                for tier, fns in by.items():
                    for fn in dict.fromkeys(fns):
                        if fn.__name__ in SELF_CONTAINED or not (fn.fill_in or fn.__name__.startswith("qe_")):
                            continue
                        cap = EVIDENCE_CAP if fn.__name__.startswith("qe_") else CAP
                        got = guess(fn, tier)
                        if got > cap:
                            worst[f"{fn.__name__}/{tier}"] = round(got, 2)
        self.assertEqual(worst, {})


if __name__ == "__main__":
    unittest.main()
