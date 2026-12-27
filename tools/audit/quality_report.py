#!/usr/bin/env python3
"""Quality report over the shipped bundles: answer tells, tier spread, repetition.

    python tools/audit/quality_report.py [--exam ID ...] [--detail]
    python tools/audit/quality_report.py --tells              cues per skill
    python tools/audit/quality_report.py --families [--all]   length cues per question family

What it measures, per exam:

* position   share of correct answers in each slot (a tell if far from even)
* longest    how often the correct answer is the single longest / shortest
             choice (a tell if far from 1/n)
* absolutes  how often wrong options, and right ones, use always/never/only/all
* tiers      for each skill, whether easy, medium and hard are told apart by
             anything but their label: share of question templates (the
             prompt with numbers and quoted text removed) that a tier does not
             share with the others
* repeats    how many questions in a skill share one template, and how many
             distinct right answers a skill has

It prints numbers; thresholds live in tools/tests/test_quality.py.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import exam_files  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
BUNDLES = ROOT / "assets" / "content"
ABSOLUTE = re.compile(r"\b(always|never|only|all|none|every|must|cannot|impossible|no one)\b", re.I)


def load(exam):
    return exam_files.load(exam, BUNDLES)["questions"]


def exams():
    return json.loads((BUNDLES / "exams.json").read_text(encoding="utf-8"))["enabled"]


def template(prompt):
    """The prompt with the parts that vary from item to item removed."""
    t = re.sub(r"“[^”]*”|\"[^\"]*\"", "Q", prompt)
    t = re.sub(r"[-−]?\d[\d,]*(\.\d+)?", "N", t)
    t = re.sub(r"\b[A-Z][a-z]+\b(?!\s*[.:?])", "W", t)      # names and capitalised terms
    return re.sub(r"\s+", " ", t).strip().lower()


def right_of(q):
    return next(c["text"] for c in q["choices"] if c["id"] == q["correct_choice"])


def measure(exam):
    qs = [q for q in load(exam) if q.get("choices")]
    n = len(qs)
    slots = collections.Counter()
    longest = shortest = 0
    abs_right = abs_wrong = n_wrong = 0
    for q in qs:
        ids = [c["id"] for c in q["choices"]]
        slots[ids.index(q["correct_choice"])] += 1
        lens = sorted(len(c["text"]) for c in q["choices"])
        r = len(right_of(q))
        longest += r == lens[-1] and lens[-1] > lens[-2] * 1.25
        shortest += r == lens[0] and lens[0] * 1.25 < lens[1]
        for c in q["choices"]:
            hit = bool(ABSOLUTE.search(c["text"]))
            if c["id"] == q["correct_choice"]:
                abs_right += hit
            else:
                abs_wrong += hit
                n_wrong += 1
    k = max(len(q["choices"]) for q in qs)
    by_skill = collections.defaultdict(lambda: collections.defaultdict(list))
    for q in qs:
        by_skill[q["skill"]][q["difficulty"]].append(q)
    tier_rows, repeat_rows = [], []
    for skill, tiers in by_skill.items():
        temps = {d: collections.Counter(form(q) for q in v) for d, v in tiers.items()}
        own = {}
        for d, cnt in temps.items():
            others = set().union(*(set(c) for e, c in temps.items() if e != d)) if len(temps) > 1 else set()
            own[d] = sum(v for t, v in cnt.items() if t not in others) / max(1, sum(cnt.values()))
        allq = [q for v in tiers.values() for q in v]
        tcount = collections.Counter(form(q) for q in allq)
        answers = len({right_of(q) for q in allq})
        tier_rows.append((skill, own))
        repeat_rows.append((skill, len(allq), len(tcount), tcount.most_common(1)[0][1], answers))
    return {
        "exam": exam, "n": n, "choices": k,
        "position": [round(slots[i] / n, 3) for i in range(k)],
        "longest": round(longest / n, 3), "shortest": round(shortest / n, 3),
        "abs_right": round(abs_right / n, 3), "abs_wrong": round(abs_wrong / max(1, n_wrong), 3),
        "tiers": tier_rows, "repeats": repeat_rows,
    }


_CODE_WORDS = ("IF", "ELSE", "REPEAT UNTIL", "TIMES", "FOR EACH", "PROCEDURE", "MOD", " AND ", " OR ", "NOT ",
               "APPEND", "INSERT", "REMOVE", "LENGTH", "CAN_MOVE", "ROTATE", "[")


def form(q):
    """The form of a question: its prompt with the particulars removed. Program
    questions nearly all share one prompt ("What is displayed when the program
    runs?"), so for them the form is the shape of the program as well: which
    constructs it uses and how deeply they nest."""
    t = template(q["prompt"])
    stim = q.get("stimulus") or {}
    if stim.get("type") == "code":
        body = stim.get("text", "")
        depth = max((len(line) - len(line.lstrip(" "))) // 3 for line in body.split("\n"))
        t += " |code:" + ",".join(w.strip() for w in _CODE_WORDS if w in body) + f"|depth{depth}"
    return t


CATCH_ALL = re.compile(r"^(none|all) of the|^in none of|cannot be determined|not enough information|^no change$|"
                       r"^delete it$", re.I)
PLAIN_NUMBER = re.compile(r"^[−-]?\$?\d[\d,]*(\.\d+)?%?$")


def _number(text):
    return float(text.replace("−", "-").replace("$", "").replace(",", "").replace("%", ""))


def tells(exam, min_n=30):
    """Cues that would let a test-taker beat chance without knowing the material.

    Per skill (and for the exam as a whole): how often the right answer is the
    longest or the shortest choice (ties share the credit, so chance is 1/k),
    where it falls when all the choices are numbers (smallest ... largest), and
    how often a catch-all choice ("cannot be determined", "DELETE it") is right.
    """
    qs = [q for q in load(exam) if q.get("choices")]
    rows = collections.defaultdict(lambda: collections.defaultdict(float))
    for q in qs:
        texts = [c["text"] for c in q["choices"]]
        right = right_of(q)
        k = len(texts)
        for key in (q["skill"], "*"):
            r = rows[key]
            r["n"] += 1
            r["chance"] += 1 / k
            lens = [len(t) for t in texts]
            if len(right) == max(lens):
                r["longest"] += 1 / lens.count(max(lens))
            if len(right) == min(lens):
                r["shortest"] += 1 / lens.count(min(lens))
            if all(PLAIN_NUMBER.match(t) for t in texts) and len({_number(t) for t in texts}) == k:
                order = sorted(_number(t) for t in texts)
                rank = order.index(_number(right))
                r["numeric"] += 1
                r["low"] += rank == 0
                r["high"] += rank == k - 1
                r["num_chance"] += 1 / k
            for t in texts:
                if CATCH_ALL.search(t):
                    r["catch_shown"] += 1
                    r["catch_right"] += t == right
                    r["catch_chance"] += 1 / k
    out = {}
    for key, r in rows.items():
        if r["n"] < min_n:
            continue
        n = r["n"]
        out[key] = {
            "n": int(n), "chance": r["chance"] / n,
            "longest": r["longest"] / n, "shortest": r["shortest"] / n,
            "numeric": int(r["numeric"]),
            "low": r["low"] / r["numeric"] if r["numeric"] >= min_n else None,
            "high": r["high"] / r["numeric"] if r["numeric"] >= min_n else None,
            "num_chance": r["num_chance"] / r["numeric"] if r["numeric"] else None,
            "catch_shown": int(r["catch_shown"]),
            "catch_right": r["catch_right"] / r["catch_shown"] if r["catch_shown"] >= min_n else None,
            "catch_chance": r["catch_chance"] / r["catch_shown"] if r["catch_shown"] else None,
        }
    return out


SHOWN = re.compile(r"\[([^\]]*)\]")


def option_texts(q):
    """The options as the student weighs them. On the ACT's revision items "NO CHANGE"
    stands for the bracketed wording, so its length is that wording's length."""
    texts = {c["id"]: c["text"] for c in q["choices"]}
    if "act-no-change" in (q.get("tags") or []):
        shown = SHOWN.search(q["prompt"])
        if shown:
            texts = {i: shown.group(1) if t == "NO CHANGE" else t for i, t in texts.items()}
    return texts


def family_of(q):
    """The generator family of a question, or its skill in brackets for hand-written pools."""
    return next((t[len("family:"):] for t in q.get("tags") or [] if t.startswith("family:")), f"[{q['skill']}]")


def length_tells(questions):
    """family -> {n, skill, shortest, longest}: the share of questions whose right answer is
    strictly shorter (longer) than every other option. An exam-wide or skill-wide average
    hides a family: "its" beside "it's / their / they're" was the shortest option in 7 of
    10 questions of one family while the exam's own rate was 0.27. A fair share is about
    1 divided by the number of options."""
    rows = {}
    for q in questions:
        if not q.get("choices"):
            continue
        texts = option_texts(q)
        size = len(texts.pop(q["correct_choice"]))
        others = [len(t) for t in texts.values()]
        r = rows.setdefault(family_of(q), {"n": 0, "skill": q["skill"], "shortest": 0, "longest": 0})
        r["n"] += 1
        r["shortest"] += size < min(others)
        r["longest"] += size > max(others)
    for r in rows.values():
        r["shortest"] /= r["n"]
        r["longest"] /= r["n"]
    return rows


def family_tells(exam, min_n=25):
    return {f: r for f, r in length_tells(load(exam)).items() if r["n"] >= min_n}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--exam", action="append")
    ap.add_argument("--detail", action="store_true")
    ap.add_argument("--tells", action="store_true", help="length, numeric-rank and catch-all cues per skill")
    ap.add_argument("--families", action="store_true", help="shortest and longest rates of the right answer per family")
    ap.add_argument("--all", action="store_true", help="with --families: every family, not only those above 0.33")
    args = ap.parse_args(argv)
    if args.families:
        for exam in args.exam or exams():
            for fam, t in sorted(family_tells(exam).items(), key=lambda kv: (kv[1]["skill"], kv[0])):
                high = " ".join(k.upper() for k in ("shortest", "longest") if t[k] > 0.33)
                if high or args.all:
                    print(f"{exam:11} {t['skill']:30} {fam:28} n={t['n']:5} shortest={t['shortest']:.2f} "
                          f"longest={t['longest']:.2f} {high}")
        return 0
    if args.tells:
        for exam in args.exam or exams():
            for key, t in sorted(tells(exam).items()):
                flags = []
                if t["longest"] > t["chance"] + 0.2:
                    flags.append("LONGEST")
                if t["shortest"] > t["chance"] + 0.2:
                    flags.append("SHORTEST")
                if t["low"] is not None and (abs(t["low"] - t["num_chance"]) > 0.15
                                             or abs(t["high"] - t["num_chance"]) > 0.15):
                    flags.append("NUMERIC-RANK")
                if t["catch_right"] is not None and abs(t["catch_right"] - t["catch_chance"]) > 0.2:
                    flags.append("CATCH-ALL")
                if key == "*" or flags:
                    num = "" if t["low"] is None else f" numeric low/high={t['low']:.2f}/{t['high']:.2f}"
                    catch = "" if t["catch_right"] is None else f" catch-all right={t['catch_right']:.2f} of {t['catch_shown']}"
                    print(f"{exam:11} {key:30} n={t['n']:5} chance={t['chance']:.2f} longest={t['longest']:.2f} "
                          f"shortest={t['shortest']:.2f}{num}{catch} {' '.join(flags)}")
        return 0
    for exam in args.exam or exams():
        m = measure(exam)
        flat = [sum(o.values()) / len(o) for _, o in m["tiers"]]
        same = sum(1 for _, o in m["tiers"] if max(o.values()) < 0.34)
        thin = sum(1 for _, n, t, top, a in m["repeats"] if a < 12)
        print(f"{exam:11} n={m['n']:6} pos={m['position']} longest={m['longest']} shortest={m['shortest']} "
              f"abs r/w={m['abs_right']}/{m['abs_wrong']} tier-own={sum(flat) / len(flat):.2f} "
              f"skills-with-alike-tiers={same}/{len(m['tiers'])} skills<12-answers={thin}")
        if args.detail:
            for (skill, own), (_, n, t, top, a) in zip(m["tiers"], m["repeats"]):
                print(f"    {skill:34} q={n:4} templates={t:4} top={top:3} answers={a:4} "
                      + " ".join(f"{d[0]}={own.get(d, 0):.2f}" for d in ("easy", "medium", "hard")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
