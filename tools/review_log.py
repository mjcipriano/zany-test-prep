#!/usr/bin/env python3
"""The review log: what was checked, how, against what, and when.

A review is recorded against a unit (see review_units.py) and holds for the exact text it
was made on. When that text changes the review lapses by itself; until then nobody needs to
look the same thing up again.

    review_log.py index  [--exam X ...]     rebuild the index after a content build
    review_log.py status [--exam X]         how much is reviewed, and on what basis
    review_log.py todo   --exam X [--kind fact] [--basis memory]   units still to do
    review_log.py sheet  --exam X UNIT...   the full text of units (globs allowed), to review
    review_log.py blind  --exam X UNIT... --keys FILE   the questions without their answers
    review_log.py record NAME FILE          add reviews to content/reviews/log/NAME.jsonl
    review_log.py carry  NAME UNIT... --why TEXT   keep a review after a change that cannot matter
    review_log.py coverage [--exam X]       questions for each official topic
    review_log.py check                     for CI: everything shipped is reviewed and covered
    review_log.py report                    rewrite docs/reviews.md

``record`` reads one JSON object per line:

    {"unit": "fact:bio_cells/ribosome", "answer": "source", "facts": "source",
     "sources": ["https://… — what the page says"], "verdict": "ok", "note": "", "by": "apbio"}

answer   how the right answer was checked
    computed   worked out again by code or by hand, step by step
    passage    it follows from the text, table or picture shown with the question
    source     a page that was opened and read
    search     the summary of a web search; the page itself was not opened
    memory     the reviewer's own knowledge, nothing looked up
facts    how statements about the real world were checked: source, search, memory, or none
    (it makes no such statement). The weakest basis used for anything that matters counts.
verdict  ok, fixed (it was changed, and this review is of the new text) or open (see note)

``source`` and ``search`` need at least one entry in ``sources``: a URL and what it says, or
the path of the notes that hold them (docs/fact-checks/….md).
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures
import datetime
import fnmatch
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exam_files  # noqa: E402
from review_units import INDEX, ROOT, digest  # noqa: E402

LOG = ROOT / "content" / "reviews" / "log"
COVERAGE = ROOT / "content" / "coverage"
REPORT = ROOT / "docs" / "reviews.md"
ANSWER = ("computed", "passage", "source", "search", "memory")
FACTS = ("source", "none", "search", "memory")
VERDICTS = ("ok", "fixed", "open")
FIELDS = {"unit", "answer", "facts", "sources", "verdict", "note", "by", "date", "items"}
LEAST = 4                     # questions for every official topic that multiple choice can test


# ------------------------------------------------------------------ the index and the log
def index(exam: str) -> dict:
    return json.loads((INDEX / f"{exam}.json").read_text(encoding="utf-8"))


def exams() -> list[str]:
    return [p.stem for p in sorted(INDEX.glob("*.json"))]


def shipped() -> dict:
    """unit -> every item of it that ships, in any exam."""
    out = collections.defaultdict(set)
    for exam in exams():
        for uid, unit in index(exam)["units"].items():
            out[uid] |= set(unit["items"])
    return out


def records() -> list[dict]:
    out = []
    for path in sorted(LOG.glob("*.jsonl")):
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if line.strip():
                out.append({**json.loads(line), "_at": f"{path.name}:{n}"})
    return sorted(out, key=lambda r: r["date"])         # stable: later lines of a day win


def reviews(log=None) -> dict:
    """unit -> {item: its latest review}."""
    out = collections.defaultdict(dict)
    for r in records() if log is None else log:
        for item in r["items"]:
            out[r["unit"]][item] = r
    return out


def state(items, held) -> str:
    """never, changed (some of its text is newer than its review) or current."""
    done = [i for i in items if i in held]
    return "current" if len(done) == len(items) else "changed" if held else "never"


def weakest(items, held, field) -> str:
    order = ANSWER if field == "answer" else FACTS
    return max((held[i][field] for i in items if i in held), key=order.index)


def faults(r: dict) -> list[str]:
    bad = []
    if extra := set(r) - FIELDS - {"_at"}:
        bad.append(f"unknown fields {sorted(extra)}")
    for field, allowed in (("answer", ANSWER), ("facts", FACTS), ("verdict", VERDICTS)):
        if r.get(field) not in allowed:
            bad.append(f"{field} is {r.get(field)!r}, not one of {', '.join(allowed)}")
    if not r.get("by"):
        bad.append("no reviewer in 'by'")
    looked_up = {r.get("answer"), r.get("facts")} & {"source", "search"}
    sources = r.get("sources") or []
    if looked_up and not sources:
        bad.append("looked up, but no source is named")
    for s in sources:
        if not (s.startswith("http") or (ROOT / s.split(" ")[0].split("#")[0]).is_file()):
            bad.append(f"source is neither a URL nor a file of notes: {s[:80]}")
    if r.get("verdict") == "open" and not r.get("note"):
        bad.append("open without a note")
    return bad


def append(name: str, new: list[dict]) -> None:
    """Write reviews; one line a unit, sorted, the newest replacing an older one of the same file."""
    LOG.mkdir(parents=True, exist_ok=True)
    path = LOG / f"{name}.jsonl"
    old = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()] if path.exists() else []
    held = {r["unit"]: r for r in old}
    held.update({r["unit"]: r for r in new})
    keep = ("unit", "answer", "facts", "verdict", "by", "date", "note", "sources", "items")
    lines = [json.dumps({k: held[u][k] for k in keep if held[u].get(k)}, ensure_ascii=False) for u in sorted(held)]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# ------------------------------------------------------------------ commands
def _index_one(exam: str) -> str:
    from review_units import Exam
    built = Exam(exam)
    whole = exam_files.load(exam)
    ids = {q["question_id"] for q in whole["questions"]}
    if ids != {q["question_id"] for q in built.questions}:
        return f"{exam}: the bundle is not what the generator makes now; build the content first"
    INDEX.mkdir(parents=True, exist_ok=True)
    data = built.index(whole["exam"]["content_fingerprint"])
    units = data.pop("units")
    head = json.dumps(data, ensure_ascii=False)[:-1]
    rows = ",\n".join(f" {json.dumps(u, ensure_ascii=False)}: {json.dumps(v)}" for u, v in units.items())
    (INDEX / f"{exam}.json").write_text(f'{head}, "units": {{\n{rows}\n}}}}\n', encoding="utf-8")
    return f"{exam}: {len(units)} units for {data['questions']} questions"


def cmd_index(args):
    names = args.exam or exam_files.names()
    with concurrent.futures.ProcessPoolExecutor(max_workers=min(4, len(names))) as pool:
        lines = list(pool.map(_index_one, names))
    print("\n".join(lines))
    return any("build the content" in line for line in lines)


def picked(exam: str, patterns, kind=None):
    units = index(exam)["units"]
    for uid in units:
        if kind and not uid.startswith(kind + ":"):
            continue
        if not patterns or any(fnmatch.fnmatch(uid, p) for p in patterns):
            yield uid


def cmd_todo(args):
    held = reviews()
    n = 0
    for uid in picked(args.exam[0], args.units, args.kind):
        items = index(args.exam[0])["units"][uid]["items"]
        what = state(items, held.get(uid, {}))
        if what == "current" and args.basis:
            if args.basis not in (weakest(items, held[uid], "facts"), weakest(items, held[uid], "answer")):
                continue
            what = args.basis
        elif what == "current":
            continue
        n += 1
        print(f"{what:8} {uid}")
    print(f"{n} units")


def _show(value, depth=0) -> str:
    pad = "   " * depth
    if isinstance(value, dict):
        return "\n".join(f"{pad}{k}:{' ' + str(v) if not isinstance(v, (dict, list)) else chr(10) + _show(v, depth + 1)}"
                         for k, v in value.items() if v not in (None, "", [], {}))
    if isinstance(value, list):
        return "\n".join(f"{pad}- {_show(v, depth + 1).strip()}" for v in value)
    return f"{pad}{value}"


def cmd_sheet(args):
    from review_units import Exam, family_draws, module_of, question_view
    built = Exam(args.exam[0])
    held = reviews()
    for uid in picked(args.exam[0], args.units, args.kind):
        if args.todo and state(built.units[uid]["items"], held.get(uid, {})) == "current":
            continue
        print(f"\n===== {uid}  ({built.units[uid]['n']} questions)")
        shared = None
        if uid.startswith("family:"):
            module, name = uid.split(":", 1)[1].rsplit(".", 1)
            for fn in built.fns[name]:
                for tier, body in family_draws(fn, args.draws, "sheet", built.choices) if module_of(fn) == module else ():
                    print(f"[{tier}]\n{_show(question_view(body), 1)}")
            continue
        for item, text in built.units[uid]["items"].items():
            if isinstance(text, dict) and "stimulus" in text and "prompt" in text:
                if text["stimulus"] != shared:
                    shared = text["stimulus"]
                    print(f"[{item}] stimulus:\n{_show(shared, 1)}")
                text = {k: v for k, v in text.items() if k != "stimulus"}
            print(f"[{item}]\n{_show(text, 1)}")


def cmd_blind(args):
    """Questions of the units as a student sees them; the answers go to another file."""
    from review_units import Exam, right
    built = Exam(args.exam[0])
    want = set(picked(args.exam[0], args.units, args.kind))
    per = collections.Counter()
    keys, shared = [], None
    qs = [q for q in built.questions if want & set(built.of_question[q["question_id"]])]
    if args.shuffle:
        random.Random(7).shuffle(qs)
    for q in qs:
        uid = next(u for u in built.of_question[q["question_id"]] if u in want)
        if args.per_unit and per[uid] >= args.per_unit:
            continue
        per[uid] += 1
        keys.append({"n": len(keys) + 1, "question_id": q["question_id"], "units": built.of_question[q["question_id"]],
                     "key": q.get("correct_choice") or right(q), "right": right(q)})
        if q.get("stimulus") and q["stimulus"] != shared:
            shared = q["stimulus"]
            print(f"\n=== stimulus\n{_show(shared, 1)}")
        print(f"\n{len(keys)}. [{q['difficulty']}] {q['prompt']}")
        for c in q.get("choices") or []:
            print(f"   {c['id']}) {c['text']}")
    Path(args.keys).write_text("\n".join(json.dumps(k, ensure_ascii=False) for k in keys) + "\n", encoding="utf-8")
    print(f"\n{len(keys)} questions; the answers are in {args.keys}")


def cmd_record(args):
    ships = shipped()
    today = datetime.date.today().isoformat()
    new, bad = [], []
    for n, line in enumerate(Path(args.file).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except json.JSONDecodeError as e:
            bad.append(f"line {n}: {e}")
            continue
        r.pop("items", None)
        r.setdefault("date", today)
        r.setdefault("verdict", "ok")
        problems = faults(r)
        if r.get("unit") not in ships:
            problems.append("no such unit in the index (after a change: build, then 'index')")
        bad += [f"line {n} ({r.get('unit')}): {p}" for p in problems]
        new.append({**r, "items": sorted(ships.get(r.get("unit"), ()))})
    if bad:
        print("\n".join(bad[:60]) + f"\nnothing recorded: {len(bad)} problems", file=sys.stderr)
        return 1
    append(args.name, new)
    print(f"recorded {len(new)} reviews in content/reviews/log/{args.name}.jsonl")


def cmd_carry(args):
    ships, held = shipped(), reviews()
    new = []
    for uid, items in ships.items():
        if any(fnmatch.fnmatch(uid, p) for p in args.units) and state(items, held.get(uid, {})) == "changed":
            last = max(held[uid].values(), key=lambda r: r["date"])
            note = "; ".join(filter(None, [last.get("note"), f"carried over {datetime.date.today().isoformat()}: {args.why}"]))
            new.append({**{k: v for k, v in last.items() if k != "_at"}, "items": sorted(items), "note": note})
    append(args.name, new)
    print(f"carried {len(new)} reviews over")


def split_pattern(pattern: str) -> tuple:
    """A piece named in a coverage list, and the questions of it that are meant: "set:essay-bakery#3,10"
    means the third and the tenth, in the order in which `sheet` prints them; no "#" means all."""
    unit, _, numbers = pattern.partition("#")
    return unit, {int(n) for n in numbers.split(",")} if numbers else set()


def coverage(exam: str):
    """[(topic, questions)] for the official topics in content/coverage/<name>.json. Where one set tests
    several of them, "questions" in that file gives the code of each of its questions."""
    plan = json.loads((COVERAGE / f"{exam}.json").read_text(encoding="utf-8"))
    units = index(plan["exam"])["units"]
    coded = {u: codes.split() for u, codes in plan.get("questions", {}).items()}
    for topic in plan["topics"]:
        hit = collections.defaultdict(set)     # unit -> the numbers of its questions
        for unit, numbers in map(split_pattern, topic.get("units", ())):
            for u in units:
                if fnmatch.fnmatch(u, unit) and not u.startswith(("card:", "task:")):
                    codes = coded.get(u, [topic["code"]] * units[u]["n"])
                    hit[u] |= numbers or {n for n, code in enumerate(codes, 1) if code == topic["code"]}
        yield topic, sum(map(len, hit.values()))


def cmd_coverage(args):
    for exam in args.exam or sorted(p.stem for p in COVERAGE.glob("*.json")):
        rows = list(coverage(exam))
        thin = [(t, n) for t, n in rows if n < LEAST and not t.get("not_tested")]
        print(f"\n{exam}: {len(rows)} official topics, {len(thin)} with fewer than {LEAST} questions")
        for t, n in rows if args.all else thin:
            print(f"  {t['code']:8} {n:4}  {t['title']}{'  (' + t['not_tested'] + ')' if t.get('not_tested') else ''}")


def summary() -> list[dict]:
    held = reviews()
    out = []
    for exam in exams():
        data = index(exam)
        row = {"exam": exam, "questions": data["questions"], "units": len(data["units"]),
               "state": collections.Counter(), "answer": collections.Counter(), "facts": collections.Counter(),
               "open": 0, "last": ""}
        for uid, unit in data["units"].items():
            have = held.get(uid, {})
            row["state"][state(unit["items"], have)] += 1
            if state(unit["items"], have) == "current":
                row["answer"][weakest(unit["items"], have, "answer")] += 1
                row["facts"][weakest(unit["items"], have, "facts")] += 1
                row["open"] += any(have[i]["verdict"] == "open" for i in unit["items"])
                row["last"] = max([row["last"], *(have[i]["date"] for i in unit["items"])])
        out.append(row)
    return out


def table() -> str:
    lines = ["| Exam | Questions | Pieces | Reviewed | Answers: worked out | from the passage | from a source | from memory "
             "| Facts: read on a page | search summary | memory | none stated | Open |",
             "|---|" + "---:|" * 12]
    for r in summary():
        a, f = r["answer"], r["facts"]
        lines.append(f"| {r['exam']} | {r['questions']:,} | {r['units']:,} | {r['state']['current'] / max(1, r['units']):.0%} | "
                     f"{a['computed']} | {a['passage']} | {a['source'] + a['search']} | {a['memory']} | {f['source']} | {f['search']} | "
                     f"{f['memory']} | {f['none']} | {r['open']} |")
    return "\n".join(lines)


def cmd_status(args):
    for r in summary():
        if args.exam and r["exam"] not in args.exam:
            continue
        print(f"{r['exam']:10} {r['units']:5} units  {dict(r['state'])}  answers {dict(r['answer'])}  facts {dict(r['facts'])}"
              f"  open {r['open']}")


def report_text() -> str:
    held = reviews()
    ships = shipped()
    notes = sorted({(u, next(iter(h.values()))["note"]) for u, h in held.items()
                    if u in ships and any(r["verdict"] == "open" for i, r in h.items() if i in ships[u])})
    out = ["# What has been reviewed, and how", "",
           "Written by `python3 tools/review_log.py report`; do not edit it by hand. The log is in `content/reviews/log/`, one",
           "line a piece of content, with the pages that were read. `tools/review_log.py --help` explains the words used here.",
           "", "A *piece* is a row of facts, a text with its questions, a computed question type, a lesson or a free-response task;",
           "every question is made from one or more of them. A review holds for the exact text it was made on and lapses when the",
           "text changes. Where the last column of facts says *memory*, nothing was looked up: that is the list to work through",
           "next (`review_log.py todo --exam X --basis memory`).", "", table(), ""]
    if notes:
        out += ["## Open points", ""] + [f"- `{u}`: {n}" for u, n in notes] + [""]
    out += ["## Official topics", "", "| Exam | Topics on the official list | Not for multiple choice | Fewest questions on a topic |",
            "|---|---:|---:|---:|"]
    for path in sorted(COVERAGE.glob("*.json")):
        rows = list(coverage(path.stem))
        tested = [n for t, n in rows if not t.get("not_tested")]
        out.append(f"| {path.stem} | {len(rows)} | {len(rows) - len(tested)} | {min(tested, default=0)} |")
    return "\n".join(out) + "\n"


def cmd_report(_args):
    REPORT.write_text(report_text(), encoding="utf-8")
    print(f"wrote {REPORT.relative_to(ROOT)}")


def check() -> list[str]:
    """Everything that would make the log untrue or incomplete."""
    bad = [f"{r['_at']} ({r.get('unit')}): {p}" for r in records() for p in faults(r)]
    held = reviews()
    for exam in exam_files.names():
        if exam not in exams():
            bad.append(f"{exam}: no index; run review_log.py index")
            continue
        data = index(exam)
        now = exam_files.load(exam)["exam"]["content_fingerprint"]
        if data["content_fingerprint"] != now:
            bad.append(f"{exam}: the index is of older content; run review_log.py index --exam {exam}")
        for uid, unit in data["units"].items():
            if (what := state(unit["items"], held.get(uid, {}))) != "current":
                bad.append(f"{exam}: {uid} " + ("has not been reviewed" if what == "never" else "changed after its review"))
    for path in sorted(COVERAGE.glob("*.json")):
        for topic, n in coverage(path.stem):
            if n < LEAST and not topic.get("not_tested"):
                bad.append(f"{path.stem}: topic {topic['code']} ({topic['title']}) has {n} questions")
    return bad


def cmd_check(_args):
    bad = check()
    print("\n".join(bad[:80]) + (f"\n… {len(bad)} problems" if bad else "every piece that ships has a current review"))
    return bool(bad)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("index", "status", "todo", "sheet", "blind", "coverage", "check", "report", "record", "carry"):
        p = sub.add_parser(name)
        p.set_defaults(run=globals()[f"cmd_{name}"])
        if name in ("index", "status", "coverage"):
            p.add_argument("--exam", nargs="*", action="extend", default=None)
        if name in ("todo", "sheet", "blind"):
            p.add_argument("--exam", nargs=1, required=True)
            p.add_argument("--kind", choices=["fact", "form", "family", "set", "pool", "card", "task"])
            p.add_argument("units", nargs="*")
        if name == "todo":
            p.add_argument("--basis", choices=sorted(set(ANSWER) | set(FACTS)), help="list current reviews that rest on this")
        if name == "sheet":
            p.add_argument("--draws", type=int, default=2, help="questions of each tier to show for a computed type")
            p.add_argument("--todo", action="store_true", help="leave out what has a current review")
        if name == "blind":
            p.add_argument("--keys", required=True)
            p.add_argument("--per-unit", type=int, default=0)
            p.add_argument("--shuffle", action="store_true")
        if name == "coverage":
            p.add_argument("--all", action="store_true")
        if name in ("record", "carry"):
            p.add_argument("name")
        if name == "record":
            p.add_argument("file")
        if name == "carry":
            p.add_argument("units", nargs="+")
            p.add_argument("--why", required=True)
    args = ap.parse_args()
    sys.exit(int(bool(args.run(args))))


if __name__ == "__main__":
    main()
