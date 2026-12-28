"""More of the AP Computer Science Principles exam.

* Boolean and list-procedure programs, and robot programs on a grid, all in
  the exam's pseudocode and all answered by running the same steps here.
* Two-answer questions. The exam asks for two of four options; the app has
  one answer per question, so the four statements are numbered and the
  choices are pairs ("I and III").
* Reading sets: a passage about a computing innovation with five questions,
  written by hand, as in the exam's single reading set.
"""
from __future__ import annotations

from . import concept_gen
from .ap_core import Degenerate, by_rank, code, passage, retrying, text
from .csp_code import RUN, TAGS, ask, block, listing
from .teaching_ap import card
from .wrong_concepts import WRONG
from .wrong_more import NEAR

# --------------------------------------------------------------------------- Boolean expressions

_CMP = {">": lambda x, y: x > y, "<": lambda x, y: x < y, "≥": lambda x, y: x >= y,
        "≤": lambda x, y: x <= y, "=": lambda x, y: x == y, "≠": lambda x, y: x != y}


def _b(v):
    return "true" if v else "false"


def _compare(rng, env, ops=(">", "<", "≥", "≤")):
    """A comparison of two of the program's variables: (text, value)."""
    a, b = rng.sample(sorted(env), 2)
    op = rng.choice(ops)
    return f"{a} {op} {b}", _CMP[op](env[a], env[b])


@retrying
def cp_bool(rng, d):
    """Boolean values: comparisons joined by NOT, AND and OR."""
    env = dict(zip("xyz", rng.sample(range(2, 20), 3)))
    if rng.random() < 0.4:
        env["z"] = env["y"]                       # an equal pair, so that ≥ and > differ
    setup = [f"{k} ← {v}" for k, v in env.items()]
    if d == "easy":
        t1, v1 = _compare(rng, env)
        t2, v2 = _compare(rng, env)
        p, q = v1, not v2
        lines = [f"p ← ({t1})", f"q ← NOT ({t2})"]
        why = f"{t1} is {_b(v1)}, so p is {_b(p)}. {t2} is {_b(v2)}, and NOT reverses it, so q is {_b(q)}."
    elif d == "medium":
        (t1, v1), (t2, v2), (t3, v3) = _compare(rng, env), _compare(rng, env), _compare(rng, env, ("=", "≠", "≥", "≤"))
        if t1 == t2 or t2 == t3:
            raise Degenerate("the same comparison twice in one line")
        # AND first or OR first, so that no one pair of values is the usual answer
        if rng.random() < 0.5:
            p, q = v1 and v2, v2 or v3
            lines = [f"p ← ({t1}) AND ({t2})", f"q ← ({t2}) OR ({t3})"]
            why = (f"{t1} is {_b(v1)}, {t2} is {_b(v2)} and {t3} is {_b(v3)}. AND needs both sides true, so p is {_b(p)}; "
                   f"OR needs at least one, so q is {_b(q)}.")
        else:
            p, q = v1 or v2, v2 and v3
            lines = [f"p ← ({t1}) OR ({t2})", f"q ← ({t2}) AND ({t3})"]
            why = (f"{t1} is {_b(v1)}, {t2} is {_b(v2)} and {t3} is {_b(v3)}. OR needs at least one side true, so p is {_b(p)}; "
                   f"AND needs both, so q is {_b(q)}.")
    else:
        (t1, v1), (t2, v2), (t3, v3) = _compare(rng, env), _compare(rng, env, ("=", "≠")), _compare(rng, env)
        even = env["x"] % 2 == 0
        if rng.random() < 0.5:
            inner, p, word = v1 or v2, not (v1 or v2), "OR"
        else:
            inner, p, word = v1 and v2, not (v1 and v2), "AND"
        if rng.random() < 0.5:
            q = (not v3) and (even or v1)
            second = f"q ← (NOT ({t3})) AND ((x MOD 2 = 0) OR ({t1}))"
            tail = f"so q is {_b(not v3)} AND {_b(even or v1)}, which is {_b(q)}"
        else:
            q = (not v3) or (even and v1)
            second = f"q ← (NOT ({t3})) OR ((x MOD 2 = 0) AND ({t1}))"
            tail = f"so q is {_b(not v3)} OR {_b(even and v1)}, which is {_b(q)}"
        lines = [f"p ← NOT (({t1}) {word} ({t2}))", second]
        why = (f"{t1} is {_b(v1)} and {t2} is {_b(v2)}, so the {word} is {_b(inner)} and p is {_b(p)}. {t3} is {_b(v3)}; "
               f"x MOD 2 = 0 is {_b(even)}; {tail}.")
    stim = listing(*setup, *lines, "DISPLAY(p)", "DISPLAY(q)")
    right = f"{_b(p)} {_b(q)}"

    def note(a, b):
        """Which of the two values this option has wrong, and what it should be."""
        off = [f"{name} is {_b(v)}" for name, v, w in (("p", p, a), ("q", q, b)) if v != w]
        return (f"The {'first' if a != p else 'second'} value is wrong: {off[0]}." if len(off) == 1 else f"Both values are wrong: {off[0]} and {off[1]}.")
    wrong = [(f"{_b(a)} {_b(b)}", note(a, b)) for a in (True, False) for b in (True, False) if (a, b) != (p, q)]
    return ask(rng, stim, RUN, right, wrong, sub="boolean_logic", tags=["boolean"], why=why)


# --------------------------------------------------------------------------- procedures that take a list

def _show(xs):
    return "[" + ", ".join(str(x) for x in xs) + "]"


@retrying
def cp_each(rng, d):
    """A procedure that walks a list with FOR EACH and returns one value."""
    if d == "easy":
        xs = rng.sample(range(2, 15), rng.choice([3, 4]))
        proc = block("PROCEDURE total(list)", "sum ← 0", *block("FOR EACH n IN list", "sum ← sum + n"), "RETURN(sum)")
        stim = listing(*proc, f"DISPLAY(total({_show(xs)}))")
        s = sum(xs)
        return ask(rng, stim, RUN, s,
                   [(xs[-1], "RETURN comes after the loop, when every value has been added."),
                    (len(xs), "That is how many values the list holds, not their total."),
                    (max(xs), "Every element is added, not only the largest."),
                    (s - xs[0], "FOR EACH starts with the first element."),
                    (s - xs[-1], "FOR EACH goes on to the last element."),
                    (s + xs[0], "sum starts at 0, so the first element is added once."),
                    (s + len(xs), "Each pass adds the element n and nothing else.")],
                   sub="procedures", tags=["procedures", "lists"],
                   why=f"The loop adds every element: {' + '.join(map(str, xs))} = {s}.")
    if d == "medium":
        xs = rng.sample(range(3, 30), rng.choice([5, 6, 7]))
        limit = rng.choice(sorted(xs)[:-1])
        proc = block("PROCEDURE above(list, limit)", "count ← 0",
                     *block("FOR EACH n IN list", *block("IF(n > limit)", "count ← count + 1")), "RETURN(count)")
        stim = listing(*proc, f"DISPLAY(above({_show(xs)}, {limit}))")
        c = sum(x > limit for x in xs)
        return ask(rng, stim, RUN, c,
                   [(c + 1, f"{limit} itself is not greater than {limit}."),
                    (len(xs) - c - 1, "The test is n > limit, not n < limit."),
                    (len(xs), "Only elements that pass the test are counted."),
                    (sum(x for x in xs if x > limit), "The procedure counts the elements; it does not add them."),
                    (len(xs) - xs.index(limit) - 1, f"Every element is tested, not only those after {limit}."),
                    (c - 1, "The first and the last element are tested too."),
                    (0, "count starts at 0 and rises for every element that passes the test.")],
                   sub="procedures", tags=["procedures", "lists"],
                   why=f"The elements greater than {limit} are {', '.join(str(x) for x in xs if x > limit)}: {c} of them." if c > 1
                   else f"Only {max(xs)} is greater than {limit}, so above returns 1.")
    a, b = rng.sample(range(2, 20), 5), rng.sample(range(2, 20), 4)

    def pick(xs):
        best = xs[0]
        for n in xs:
            if n % 2 == 0 and n > best:
                best = n
        return best
    proc = block("PROCEDURE pick(list)", "best ← list[1]",
                 *block("FOR EACH n IN list", *block("IF((n MOD 2 = 0) AND (n > best))", "best ← n")), "RETURN(best)")
    stim = listing(*proc, f"DISPLAY(pick({_show(a)}) + pick({_show(b)}))")
    right = pick(a) + pick(b)
    return ask(rng, stim, RUN, right,
               [(max(a) + max(b), "An odd value never replaces best, however large it is."),
                (a[0] + b[0], "best starts as the first element, but a larger even value replaces it."),
                (a[0] + pick(b), f"In the first list {pick(a)} replaces the first element."), (pick(a) + b[0], f"In the second list {pick(b)} replaces the first element."),
                (max([x for x in a if x % 2 == 0] or [a[0]]) + max([x for x in b if x % 2 == 0] or [b[0]]),
                 "An even value replaces best only if it is also greater than best."),
                (a[0] + right, "best is replaced by the larger value; the first element is not added to it."),
                (pick(a), "That is the first call alone; the second one is added."),
                (pick(b), "That is the second call alone; the first one is added."),
                (max(a) + pick(b), "An odd value never replaces best, however large it is."),
                (pick(a) + max(b), "An odd value never replaces best, however large it is.")],
               sub="procedures", tags=["procedures", "lists"],
               why=f"pick returns the first element unless a larger even value follows it: {pick(a)} for the first list and "
                   f"{pick(b)} for the second. {pick(a)} + {pick(b)} = {right}.")


# --------------------------------------------------------------------------- the robot

_DIRS = [(-1, 0), (0, 1), (1, 0), (0, -1)]          # up, right, down, left
_ARROW = "▲▶▼◀"
_FACING = ["up", "right", "down", "left"]
_REL = {"forward": 0, "right": 1, "backward": 2, "left": 3}


def _legend(blocked):
    return ("The triangle is the robot and points the way it faces. " + ("Filled squares are blocked. " if blocked else "")
            + "Rows are numbered from the top and columns from the left. ")


def _grid(rows, cols, blocked, pos, facing, goal=None):
    out = []
    for r in range(rows):
        cells = []
        for c in range(cols):
            cells.append(_ARROW[facing] if (r, c) == pos else "■" if (r, c) in blocked
                         else "░" if (r, c) == goal else "·")
        out.append(" ".join(cells))
    return out


def _open(rows, cols, blocked, pos):
    return 0 <= pos[0] < rows and 0 <= pos[1] < cols and pos not in blocked


def _run(prog, rows, cols, blocked, pos, facing, turn_moves=False):
    """Run a robot program. Returns (position, facing, forward moves, crashed).
    A move into a blocked square or off the grid ends the program, as on the
    exam's reference sheet."""
    state = {"pos": pos, "dir": facing, "moves": 0, "steps": 0, "crashed": False}

    def ahead(rel=0):
        dr, dc = _DIRS[(state["dir"] + rel) % 4]
        return state["pos"][0] + dr, state["pos"][1] + dc

    def forward():
        if not _open(rows, cols, blocked, ahead()):
            state["crashed"] = True
            return
        state["pos"] = ahead()
        state["moves"] += 1

    def run(ops):
        for op in ops:
            state["steps"] += 1
            if state["crashed"] or state["steps"] > 400:
                state["crashed"] = True
                return
            if op == "F":
                forward()
            elif op in ("L", "R"):
                state["dir"] = (state["dir"] + (3 if op == "L" else 1)) % 4
                if turn_moves:
                    forward()
            elif op[0] == "REP":
                for _ in range(op[1]):
                    run(op[2])
            elif op[0] == "UNTIL":                  # REPEAT UNTIL(NOT CAN_MOVE(forward))
                while _open(rows, cols, blocked, ahead()) and not state["crashed"]:
                    run(op[1])
            elif op[0] == "IFCAN":
                run(op[2] if _open(rows, cols, blocked, ahead(_REL[op[1]])) else op[3])
    run(prog)
    return state["pos"], state["dir"], state["moves"], state["crashed"]


_OPS = {"F": "MOVE_FORWARD()", "L": "ROTATE_LEFT()", "R": "ROTATE_RIGHT()"}


def _program(prog):
    out = []
    for op in prog:
        if isinstance(op, str):
            out.append(_OPS[op])
        elif op[0] == "REP":
            out += block(f"REPEAT {op[1]} TIMES", *_program(op[2]))
        elif op[0] == "UNTIL":
            out += block("REPEAT UNTIL(NOT CAN_MOVE(forward))", *_program(op[1]))
        else:
            out += block(f"IF(CAN_MOVE({op[1]}))", *_program(op[2])) + block("ELSE", *_program(op[3]))
    return out


def _swap(prog):
    """The same program with left and right turns exchanged."""
    out = []
    for op in prog:
        if op in ("L", "R"):
            out.append("R" if op == "L" else "L")
        elif isinstance(op, str):
            out.append(op)
        elif op[0] == "REP":
            out.append(("REP", op[1], _swap(op[2])))
        elif op[0] == "UNTIL":
            out.append(("UNTIL", _swap(op[1])))
        else:
            out.append(("IFCAN", {"left": "right", "right": "left"}.get(op[1], op[1]), _swap(op[2]), _swap(op[3])))
    return out


def _scene(rng, d, rows=4, cols=5):
    n = {"easy": 0, "medium": 2, "hard": 3}[d]
    cells = [(r, c) for r in range(rows) for c in range(cols)]
    pos = rng.choice(cells)
    blocked = set(rng.sample([c for c in cells if c != pos], n))
    return rows, cols, blocked, pos, rng.randrange(4)


def _random_program(rng, d):
    turn = lambda: rng.choice("LR")
    if d == "easy":
        prog = ["F"] * rng.choice([3, 4]) + [turn() for _ in range(rng.choice([1, 2]))]
        rng.shuffle(prog)
        return prog + ["F"]
    if d == "medium":
        return rng.choice([
            [("REP", rng.choice([2, 3]), ["F"]), turn(), ("REP", 2, ["F"])],
            ["F", turn(), ("REP", rng.choice([2, 3]), ["F"]), turn(), "F"],
            [("REP", 2, ["F", turn()]), "F"],
            [turn(), ("REP", 2, ["F", "F", turn()])],
        ])
    return rng.choice([
        [("UNTIL", ["F"]), turn(), ("UNTIL", ["F"])],
        [("UNTIL", ["F"]), ("IFCAN", "left", ["L", "F"], ["R", "F"])],
        [("REP", 2, [("IFCAN", "forward", ["F"], [turn()])]), ("UNTIL", ["F"])],
        [("IFCAN", "right", ["R"], ["L"]), ("UNTIL", ["F"]), turn(), "F"],
    ])


def _legal(rng, d, moved=2, make=None, exactly=None):
    """A scene and a program that runs to its end without hitting anything, with at least ``moved``
    forward moves, or ``exactly`` so many."""
    for _ in range(1500 if exactly else 400):
        rows, cols, blocked, pos, facing = _scene(rng, d)
        prog = (make or _random_program)(rng, d)
        end, face, moves, crashed = _run(prog, rows, cols, blocked, pos, facing)
        if not crashed and moves >= moved and end != pos and exactly in (None, moves):
            return rows, cols, blocked, pos, facing, prog, end, face, moves
    raise Degenerate("no legal robot program")


def _where(pos, facing):
    return f"Row {pos[0] + 1}, column {pos[1] + 1}, facing {_FACING[facing]}"


def _robot_stim(rows, cols, blocked, pos, facing, prog, goal=None):
    return code("\n".join(_grid(rows, cols, blocked, pos, facing, goal) + [""] + _program(prog)), title="Grid and program")


@retrying
def cp_robot(rng, d):
    """Where a robot program leaves the robot."""
    rows, cols, blocked, pos, facing, prog, end, face, _ = _legal(rng, d)
    scene = (rows, cols, blocked, pos, facing)
    swapped = _run(_swap(prog), *scene)
    short = _run(prog[:-1], *scene)
    moving = _run(prog, *scene, turn_moves=True)
    wrong = [(_where(swapped[0], swapped[1]), "ROTATE_LEFT turns the robot counterclockwise and ROTATE_RIGHT clockwise."),
             (_where(end, facing), "Each ROTATE changes the way the robot faces."),
             (_where(short[0], short[1]), "Run every line, including the last."),
             (_where(moving[0], moving[1]), "A ROTATE turns the robot in place; only MOVE_FORWARD changes its square."),
             (_where(pos, face), "MOVE_FORWARD takes the robot one square in the direction it faces.")]
    return ask(rng, _robot_stim(*scene, prog),
               _legend(blocked) + "Where is the robot, and which way does it face, after the program runs?", _where(end, face), wrong,
               sub="robot", tags=["robot"],
               why=f"Starting in row {pos[0] + 1}, column {pos[1] + 1}, facing {_FACING[facing]}, the robot makes "
                   f"{_moves(prog, scene)} and ends in row {end[0] + 1}, column {end[1] + 1}, facing {_FACING[face]}.")


def _moves(prog, scene):
    n = _run(prog, *scene)[2]
    return f"{n} forward move{'s' if n != 1 else ''}"


def _count_program(rng, d):
    """No loops: two to five forward moves and one or two turns in any order, then a last move."""
    prog = ["F"] * rng.choice([2, 3, 4, 5]) + [rng.choice("LR") for _ in range(rng.choice([1, 2]))]
    rng.shuffle(prog)
    return prog + ["F"]


@retrying
def cp_robot_count(rng, d):
    """How many squares a robot program moves the robot. Easy: a program with
    no loops, where the turns must not be counted. Medium and hard: loops."""
    rows, cols, blocked, pos, facing, prog, end, face, moves = _legal(
        rng, d, make=_count_program if d == "easy" else None, exactly=rng.choice([3, 4, 5, 6] if d != "medium" else [2, 3, 4, 5]))
    scene = (rows, cols, blocked, pos, facing)
    listed = "\n".join(_program(prog)).count("MOVE_FORWARD()")
    turns = _run(prog, *scene, turn_moves=True)[2]
    apart = abs(end[0] - pos[0]) + abs(end[1] - pos[1])
    swapped = _run(_swap(prog), *scene)[2]
    wrong = [(listed, "A MOVE_FORWARD inside a loop runs once for each pass of the loop."),
             (turns, "A ROTATE turns the robot in place; it does not move it forward."),
             (moves + 1, "Count the moves, not the squares the robot stands on.")]
    if apart != moves:
        wrong.insert(2, (apart, "Count every forward move, not the distance between the first and last squares."))
    if swapped != moves and d != "easy":
        wrong.append((swapped, "ROTATE_LEFT turns the robot counterclockwise and ROTATE_RIGHT clockwise."))
    if d == "easy":
        lines = len(prog)
        first = next(i for i, op in enumerate(prog) if op != "F")
        wrong += [(lines, "Count only the MOVE_FORWARD lines; a ROTATE line does not move the robot."),
                  (first or moves - first, "The robot goes on moving after it turns."),
                  (lines - listed, "That is the number of turns, not the number of forward moves.")]
    else:
        first = _run(prog[:1], *scene)[2]
        wrong += [(moves - 1, "Run every line and every pass of each loop, including the last."),
                  (moves + 2, "Count each pass of each loop once."),
                  *([(first, "The robot goes on moving after the first loop.")] if 0 < first < moves and prog[0] != "F" else [])]
    return ask(rng, _robot_stim(*scene, prog),
               _legend(blocked) + "How many times does the robot move forward one square while the program runs?", moves, wrong,
               sub="robot", tags=["robot"],
               why=f"Following the program from row {pos[0] + 1}, column {pos[1] + 1}, the robot makes {_moves(prog, scene)} "
                   f"and stops in row {end[0] + 1}, column {end[1] + 1}.")


def _path(rng, d):
    """A loop-turn-loop path to a goal: (legs, turns)."""
    legs = [rng.choice([2, 3]) for _ in range(3 if d == "hard" else 2)]
    return legs, [rng.choice("LR") for _ in legs[1:]]


def _path_prog(legs, turns):
    prog = [("REP", legs[0], ["F"])]
    for turn, leg in zip(turns, legs[1:]):
        prog += [turn, ("REP", leg, ["F"])]
    return prog


_ORD = ["first", "second", "third"]


def _describe(legs, turns):
    parts = [f"{legs[0]} squares forward"]
    for turn, leg in zip(turns, legs[1:]):
        parts += [f"turn {'left' if turn == 'L' else 'right'}", f"{leg} squares forward"]
    return ", ".join(parts)


def _landing(end, facing, crashed, blocked):
    where = f"row {end[0] + 1}, column {end[1] + 1}"
    if not crashed:
        return f"With that change the robot ends in {where}."
    dr, dc = _DIRS[facing]
    ahead = "a blocked square" if (end[0] + dr, end[1] + dc) in blocked else "the edge of the grid"
    return f"With that change the robot meets {ahead} in {where}, and the program stops there."


@retrying
def cp_robot_fix(rng, d):
    """Find the one change that makes a robot program reach its goal: two legs and a turn, three legs
    and two turns, and at hard three legs among blocked squares."""
    rows = cols = 5
    for _ in range(300):
        legs, turns = _path(rng, "easy" if d == "easy" else "hard")
        pos = (rng.randrange(rows), rng.randrange(cols))
        facing = rng.randrange(4)
        goal, _, _, crashed = _run(_path_prog(legs, turns), rows, cols, set(), pos, facing)
        if not crashed and goal != pos:
            break
    else:
        raise Degenerate("no path fits the grid")
    blocked = set()
    if d == "hard":                             # squares beside the path, so that some repairs run into one
        path = {pos}
        prog = _path_prog(legs, turns)
        for k in range(1, 3 * sum(legs)):
            flat = [op for part in prog for op in (["F"] * part[1] if part[0] == "REP" else [part])]
            path.add(_run(flat[:k], rows, cols, set(), pos, facing)[0])
        beside = sorted({(r + dr, c + dc) for r, c in path for dr, dc in _DIRS if 0 <= r + dr < rows and 0 <= c + dc < cols} - path)
        blocked = set(rng.sample(beside, min(3, len(beside))))
    scene = (rows, cols, blocked, pos, facing)

    def ends(l, t):
        end, face, _, crashed = _run(_path_prog(l, t), *scene)
        return end, face, crashed

    reaches = lambda l, t: ends(l, t)[0::2] == (goal, False)

    # every single change to a program: (what kind, its description, legs, turns)
    def changes(l, t):
        out = []
        for i, n in enumerate(l):
            for m in (n - 1, n + 1):
                if m >= 1:
                    out.append(("loop", f"Change the {_ORD[i]} loop to REPEAT {m} TIMES", l[:i] + [m] + l[i + 1:], t))
        for i, turn in enumerate(t):
            other = "R" if turn == "L" else "L"
            # with two turns, name the turn by its place: "the second ROTATE_LEFT()" misleads when only one is a left turn
            desc = (f"Replace the {_OPS[turn]} with {_OPS[other]}" if len(t) == 1
                    else f"Replace the {_ORD[i]} turn, {_OPS[turn]}, with {_OPS[other]}")
            out.append(("turn", desc, l, t[:i] + [other] + t[i + 1:]))
        return out

    # The kind of the right change and the kinds of the four options are drawn apart from each other. Until v3.21
    # the medium tier always offered one new turn among three loop changes, and the turn was always right.
    many = len(turns) == 2
    kind = "turn" if rng.random() < (0.35 if many else 0.3) else "loop"
    _, _, blegs, bturns = rng.choice([c for c in changes(legs, turns) if c[0] == kind and not reaches(c[2], c[3])] or [(0, 0, 0, 0)])
    if not blegs:
        raise Degenerate("no bug breaks the path")
    fixes = changes(blegs, bturns)
    right = [desc for _, desc, l, t in fixes if reaches(l, t)]
    if len(right) != 1:
        raise Degenerate("fix is not unique")
    wrong = {k: [(desc, _landing(*ends(l, t), blocked)) for k2, desc, l, t in fixes if k2 == k and not reaches(l, t)] for k in ("loop", "turn")}
    turn_options = (2 if many else 1) - (kind == "turn")
    if len(wrong["turn"]) < turn_options or len(wrong["loop"]) < 3 - turn_options:
        raise Degenerate("too few wrong changes")
    kept = rng.sample(wrong["turn"], turn_options) + rng.sample(wrong["loop"], 3 - turn_options)
    return text(rng, _legend(blocked) + "The shaded square is the goal. The program is meant to leave the robot on the shaded square, but "
                     "it does not. Which single change makes it work?", right[0], kept, sub="robot", est=100,
                tags=TAGS + ["robot", "debugging"], stim=_robot_stim(*scene, _path_prog(blegs, bturns), goal),
                why=f"The shaded square is in row {goal[0] + 1}, column {goal[1] + 1}. To reach it the robot must go "
                    f"{_describe(legs, turns)}.")


# --------------------------------------------------------------------------- two-answer questions

SELECT_TWO = "select-two"
_ROMAN = ["I", "II", "III", "IV"]
_PAIRS = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]


def _off(pair, truth, right):
    """The note on a wrong pair: which of its lines are wrong, and which right one it leaves out."""
    bad = [_ROMAN[i] for i in pair if not truth[i]]
    if len(bad) == 2:
        return f"Neither {bad[0]} nor {bad[1]} is correct."
    return f"{bad[0]} is not correct. {_ROMAN[next(i for i in right if i not in pair)]} is."


def two_of(skill, prefix, overlap=""):
    """A two-answer family for one concept table: four numbered pairings of a
    term with a definition or a situation, two of them right. Wrong pairings
    use the wrong definitions written for the term, or the situation of a
    term it cannot be confused with."""
    def cs_two(rng, d):
        rows = concept_gen.ROWS[skill]
        apart = concept_gen.parse_overlap(overlap, rows)
        table = WRONG[skill.split("_")[0]]
        near = NEAR.get(skill.split("_")[0], {})
        four = rng.sample(rows, 4)
        truth = [True, True, False, False]
        rng.shuffle(truth)
        kinds = {"easy": ["def"] * 4, "medium": ["sit"] * 4}.get(d) or rng.sample(["def", "def", "sit", "sit"], 4)
        lines, notes = [], []
        for i, (row, true, kind) in enumerate(zip(four, truth, kinds)):
            term = row[0]
            if kind == "def":
                shown = row[1] if true else rng.choice(table[term])
                if not true:
                    notes.append(f"{_ROMAN[i]}: {term} means {row[1]}.")
            elif true:
                shown = rng.choice(row[2:4])
            elif term in near:
                shown = rng.choice(near[term])
                notes.append(f"{_ROMAN[i]}: that situation does not show {term}, which means {row[1]}.")
            else:
                others = [r for r in rows if r[0] != term and frozenset((r[0], term)) not in apart and r[4] != row[4]]
                other = rng.choice(others or [r for r in rows if r[0] != term and frozenset((r[0], term)) not in apart])
                shown = rng.choice(other[2:4])
                notes.append(f"{_ROMAN[i]}: that situation shows {other[0]}.")
            shown = shown if shown[-1] in "?!" else shown.rstrip(".") + "."   # a question keeps its own mark
            lines.append(f"{_ROMAN[i]}. {concept_gen.cap(term)}: {shown}")
        ask_for = {"easy": "Each line pairs a term with a definition. Which two definitions are correct?",
                   "medium": "Each line pairs a term with a situation. In which two does the situation illustrate the term?",
                   "hard": "Each line pairs a term with a definition or a situation. Which two pairings are correct?"}[d]
        name = lambda pair: f"{_ROMAN[pair[0]]} and {_ROMAN[pair[1]]}"
        right = tuple(i for i, t in enumerate(truth) if t)
        wrong = [p for p in _PAIRS if p != right]
        rng.shuffle(wrong)
        return text(rng, ask_for, name(right),
                    [(name(p), _off(p, truth, right)) for p in wrong[:3]],
                    sub="two_answers", est=100, tags=["computer_science", SELECT_TWO],
                    stim=passage("\n".join(lines), "Pairings"),
                    why=f"{name(right)} are correct. " + " ".join(notes))
    cs_two.__name__ = f"{prefix}_two"
    cs_two.__doc__ = f"Two correct pairings out of four ({skill})"
    return cs_two


# --------------------------------------------------------------------------- reading sets

READ = []          # (tier, stimulus, [(prompt, right, [three wrong], why) x 5])


def _r(tier, title, body, questions):
    assert len(questions) == 5, title
    READ.append((tier, passage(" ".join(body.split()), f"{title} · a computing innovation, described for this practice set"),
                 questions))


_r("easy", "Dock Watch", """
A city's bike-share program has 200 docking stations. Riders unlock a bike with a phone app, and the app records where
and when each trip starts and ends. Every night, software studies the last four weeks of trips and predicts which
stations will run out of bikes the next morning and which will be full. Trucks then move bikes before the morning rush.
Since the system began, riders find an empty station about half as often as before. The trip records are kept for a
year. They include the rider's account number, so the same rider's trips can be linked together, although names are
stored in a separate database.
""", [
    ("What is the main purpose of the innovation described in the passage?",
     "To predict where bikes will be needed so they can be moved in time",
     ["To charge riders different prices at different stations", "To find and report riders who keep bikes for too long",
      "To decide in which streets the city should build its new bicycle lanes"],
     "The software predicts empty and full stations so that trucks can rebalance bikes before the rush."),
    ("Which data does the system use to make its predictions?",
     "Start and end stations and times of recent trips",
     ["Riders' names, ages and home addresses", "Weather forecasts and the city's traffic reports",
      "Photographs of each station taken every morning"],
     "It studies “the last four weeks of trips,” each recorded with where and when it starts and ends."),
    ("Which of the following is a benefit of the system that the passage supports?",
     "Riders less often arrive at a station that has no bikes",
     ["Riders pay less for each trip than they did before", "The city needs fewer docking stations than before",
      "Bikes are stolen much less often than they were"],
     "Riders find an empty station “about half as often as before.”"),
    ("Which of the following is the most likely privacy concern raised by the system?",
     "A rider's regular movements could be worked out from linked trips",
     ["Riders' passwords are shown to the truck drivers who move the bikes each night", "The predictions could be wrong on days with heavy rain",
      "The app could run slowly on older models of phone"],
     "Trips carry an account number, so one rider's trips can be linked into a pattern of where that person goes and when."),
    ("Storing names in a separate database from the trip records is best described as an attempt to",
     "make it harder to connect a trip to an identifiable person",
     ["make the nightly predictions run more quickly", "keep the trip records safe if one of the trucks breaks down on its round",
      "let riders see and correct their own trip records"],
     "Separating identity from activity reduces, though it does not remove, the risk of identifying a rider."),
])

_r("easy", "Shelf Sense", """
A public library has added a feature to its website called Shelf Sense. When a member borrows a book, the system looks
for other members who borrowed the same book and lists the titles they borrowed most often. It shows the top five as
suggestions. Members can switch the feature off, and then their loans are not used for anyone's suggestions. In the
first year, loans of older books rose by a tenth, since suggestions often pointed to titles that had sat on the shelves
for years. Staff have noticed one drawback. Books that are already popular are suggested most, so new authors, whose
books have few loans, almost never appear.
""", [
    ("How does Shelf Sense choose the titles it suggests?",
     "By finding what other borrowers of the same book also borrowed",
     ["By asking librarians to list their favorite books", "By choosing the newest books that the library owns",
      "By reading each book and comparing its subject and style with the others"],
     "It lists the titles most often borrowed by members who borrowed the same book."),
    ("Which input is necessary for the system to work?",
     "Members' borrowing records",
     ["Members' home addresses", "Reviews written by members", "The prices of the books"],
     "The suggestions are computed from who borrowed what."),
    ("Which effect of the system does the passage report as a benefit?",
     "Older books were borrowed more often than before",
     ["New authors' books were suggested more often", "Members borrowed fewer books in total",
      "The library had to buy fewer copies of popular books"],
     "Loans of older books “rose by a tenth.”"),
    ("The drawback that staff noticed is best described as",
     "a bias toward books that already have many loans",
     ["a security flaw that reveals members' passwords", "an error that suggests books the library does not own",
      "a delay that makes the website slow to load"],
     "A book with few loans is rarely borrowed alongside others, so it is rarely suggested; popularity feeds itself."),
    ("Letting members switch the feature off mainly addresses a concern about",
     "the use of personal data without a member's agreement",
     ["the cost of running the library's website", "the accuracy of the suggestions that are shown",
      "the number of books that a member may borrow at any one time"],
     "A member who opts out no longer has loans used for anyone's suggestions."),
])

_r("medium", "Field Eye", """
A farm cooperative flies a small drone over its members' wheat fields once a week. The drone photographs the crop, and
a program compares each image with thousands of labeled photographs of healthy and diseased wheat. It then marks on a
map the patches where disease is likely. A farmer can spray only those patches instead of the whole field, and members
report using about a third less fungicide. The labeled photographs came from a university collection of wheat grown in
one region. On two farms that grow an older variety with naturally yellowish leaves, the program has repeatedly marked
healthy plants as diseased. The cooperative shares each week's maps with all members, including the location of every
marked patch.
""", [
    ("Which of the following best describes how the program decides that a patch is diseased?",
     "It compares new images with labeled examples and finds the closest match",
     ["It measures the weight of the wheat harvested from each patch", "It follows a list of rules that the farmers typed in by hand",
      "It waits for a farmer to report disease and then marks that spot on the map"],
     "The program compares each image with thousands of labeled photographs."),
    ("Which of the following is a benefit of the innovation that the passage supports?",
     "Farmers apply less fungicide because they can treat only affected patches",
     ["Farmers no longer need to walk through their fields or inspect them at all", "Wheat grown by the members sells for a higher price",
      "Diseases are prevented from reaching any member's fields"],
     "Members report using about a third less fungicide."),
    ("The mistakes on the two farms most likely occurred because",
     "the examples the program learned from did not include that variety",
     ["the drone flew over those two farms at the wrong time of day", "the farmers on those farms entered their data incorrectly",
      "the program was given too many photographs of healthy wheat"],
     "The labeled photographs came from one region's wheat; a yellowish variety looks diseased by comparison."),
    ("Which change would most directly reduce those mistakes?",
     "Adding labeled photographs of healthy plants of the older variety",
     ["Flying the drone over every member's field twice as often as it does now", "Sharing the weekly maps with fewer members",
      "Replacing the drone's camera with a faster model"],
     "The program can only recognize what its examples cover."),
    ("Sharing every member's maps with all members raises which concern?",
     "One farmer's crop problems become known to others without that farmer's choice",
     ["The drone's photographs could be too large and too many for the cooperative to store", "The program could stop working if a member leaves",
      "Farmers might spray more fungicide than they need"],
     "A map of marked patches reveals the condition of a particular farmer's fields to everyone."),
])

_r("medium", "High Water", """
After a flood, a volunteer group built a website where residents mark flooded streets on a map and add a photograph.
A report appears at once. If three people report the same block within an hour, the block turns red, and the map tells
drivers to avoid it. During the next storm, the city's emergency office used the map to send crews, because its own
sensors covered only the main roads. The site has limits. Reports come mostly from neighborhoods where many people have
smartphones and fast connections. During the storm, one block stayed red for six hours after the water had gone,
because no one marked it clear. The site asks for no account, so anyone can post.
""", [
    ("The website is an example of crowdsourcing because it",
     "gathers information from many members of the public",
     ["stores its data on many computers in different places", "is paid for by donations from local residents",
      "was written by a large team of programmers"],
     "Residents supply the reports; the map is built from their contributions."),
    ("The rule that a block turns red only after three reports within an hour is most likely meant to",
     "reduce the effect of a single mistaken or false report",
     ["limit the number of people who can use the map at once", "make the map load more quickly during a storm",
      "give the city's own sensors time to confirm the flood"],
     "Requiring agreement among several reports makes one error less likely to mislead drivers."),
    ("Which of the following is a benefit of the site that the passage supports?",
     "It gave emergency crews information about streets the city's sensors did not cover",
     ["It stopped the flooding from spreading from the side streets to the city's main roads", "It replaced the city's sensors, which were then removed",
      "It told residents in advance when the storm would arrive"],
     "The emergency office used the map because its sensors covered only the main roads."),
    ("The passage suggests that the map may give an incomplete picture because",
     "areas with fewer smartphones and slower connections send fewer reports",
     ["photographs cannot show how deep the water on a flooded street really is", "the city's emergency office does not trust the reports",
      "three reports are too many to expect within a single hour"],
     "Reports come mostly from neighborhoods with many smartphones and fast connections: a digital divide."),
    ("Asking for no account makes the site easy to use in an emergency. Which risk does it also create?",
     "False reports are harder to trace or prevent",
     ["Residents' passwords could be stolen from the site", "The site could not be used on a smartphone",
      "The map could show only the main roads"],
     "With no accounts, anyone can post, and a false report cannot be tied to its sender."),
])

_r("hard", "Ward Signal", """
A hospital gives patients on its general wards a wrist sensor that records pulse, blood oxygen and movement every
minute. A program scores each patient's readings every quarter hour and alerts a nurse when the score suggests that the
patient may be getting worse. The program was built from the records of forty thousand earlier patients whose outcomes
were known. In a trial, serious declines were noticed about two hours sooner on average. Two problems appeared. Nurses
received so many alerts that turned out to be nothing that some began to silence them. And the sensor, which shines
light through the skin, gave less reliable oxygen readings on darker skin, so the program missed more declines among
those patients. The sensor's maker stores every reading on its own servers.
""", [
    ("Which of the following best states the purpose of the innovation?",
     "To detect that a patient is getting worse sooner than staff otherwise would",
     ["To replace the nurses who work at night on the hospital's general wards", "To record how much each patient moves about during the day",
      "To decide which patients should be admitted to the hospital"],
     "The program alerts a nurse when the score suggests a decline, and declines were noticed about two hours sooner."),
    ("The program “was built from the records of forty thousand earlier patients whose outcomes were known.” This is important because",
     "the program learns which patterns of readings came before a decline",
     ["those patients agreed to wear the sensor for a second time", "the hospital is required by law to keep its records",
      "the program copies the treatment that each earlier patient was given"],
     "With outcomes known, the readings that preceded a decline can be told apart from those that did not."),
    ("The nurses' silencing of alerts shows that",
     "many false alarms can make a warning system less effective",
     ["the nurses were not trained to read the wrist sensors", "the program produced too few alerts to be of any use",
      "the alerts arrived too late to help the patients"],
     "When most alerts are false, people stop responding, and true alerts are missed with them."),
    ("The program missed more declines among patients with darker skin. The most direct cause given in the passage is",
     "less reliable input data from the sensor for those patients",
     ["a rule in the program that treats those patients differently", "too few nurses on the wards where those patients stayed",
      "the decision to score each patient's readings every quarter hour"],
     "The sensor's light gave poorer oxygen readings on darker skin; a program can be no better than its inputs."),
    ("Which concern is raised by the fact that the sensor's maker stores every reading on its own servers?",
     "Sensitive health data is held by a third party that patients did not choose",
     ["The readings may be too numerous for a nurse to look through in a single shift", "The hospital can no longer see its own patients' scores",
      "The sensor may stop recording when a patient is asleep"],
     "Health readings are personal data; storing them outside the hospital raises questions of privacy and control."),
])

_r("hard", "Shortcut", """
A navigation app collects the speed and position of every phone that has it open and uses them to estimate travel times
on each street. When a highway slows, the app sends drivers along the fastest alternative. Average trips in one city
became four minutes shorter. The app's makers did not foresee what followed in a hillside neighborhood of narrow
streets. Each evening the app sent hundreds of cars through it, since its streets were, by the app's measure, fast.
Residents could not back out of their driveways, and a school asked for a crossing guard. Some residents began to
report false accidents in the app, so that it would send drivers elsewhere. The makers answered by giving less weight
to reports from accounts that had never been seen moving on the streets they reported.
""", [
    ("Which data does the app rely on to estimate travel times?",
     "Speeds and positions sent from the phones of its users",
     ["Schedules published by the city's transportation department", "Cameras that the app's makers fixed above each street",
      "Reports that residents type in about their own streets"],
     "It collects the speed and position of every phone that has the app open."),
    ("The traffic through the hillside neighborhood is best described as",
     "an unintended effect of optimizing for each driver's travel time",
     ["a bug that made the app report the wrong street names", "the result of an attack on the app by the residents",
      "a feature that the app's makers had planned and tested from the start"],
     "The app did what it was designed to do; the makers “did not foresee” the consequence for the neighborhood."),
    ("Who benefits and who bears the cost in the situation the passage describes?",
     "Drivers save time, while residents of the side streets bear the traffic",
     ["Residents save time, while drivers left on the highway bear the delay", "The makers earn money, while the city pays for the app",
      "The school gains a guard, while drivers lose their shortcut"],
     "Trips grew shorter for users; the neighborhood got hundreds of cars each evening."),
    ("The residents' false accident reports show that",
     "a system built on user-supplied data can be manipulated by its users",
     ["the app's estimates of travel time were wrong from the beginning", "residents had been given special access to the app's servers",
      "false reports are impossible for an app's makers to detect"],
     "Crowdsourced inputs are only as trustworthy as the people supplying them."),
    ("The makers' response, giving less weight to reports from accounts never seen moving on those streets, works by",
     "using other data about an account to judge how far to trust its report",
     ["asking the city to approve every report before it is shown", "blocking everyone who lives in the neighborhood from using the app",
      "removing the reporting feature from the app altogether"],
     "An account's own movement record becomes evidence for or against the reports it sends."),
])


# Why each wrong option is wrong, in the order in which the options stand above.
READ_NOTES = {
    "Dock Watch": [
        ["Nothing in the passage is about prices.", "Trips are recorded, but the passage does not speak of bikes that are kept too long.", "The predictions are about stations, not about bicycle lanes."],
        ["Names are stored in a separate database, and ages and addresses are not mentioned.", "That could be useful data, but the passage lists only trips.", "The system works from the trip records. There are no photographs."],
        ["The passage does not say what a trip costs.", "Nothing says that stations were closed; bikes are moved between them.", "Stolen bikes are not mentioned."],
        ["Nothing links the drivers with passwords.", "That is a question of accuracy, not of privacy.", "That is a question of speed, not of privacy."],
        ["Splitting the data does not speed up a prediction.", "A truck does not carry the records.", "Riders are not said to see their records."]],
    "Shelf Sense": [
        ["No librarian chooses titles; the system uses loans.", "New books have few loans, so they are hardly ever suggested.", "The system never looks at what is in a book."],
        ["Addresses play no part in the suggestions.", "The passage mentions loans, not reviews.", "Prices play no part in the suggestions."],
        ["New authors almost never appear. That is the drawback.", "Loans of older books rose; nothing says that the total fell.", "The passage does not say how many copies were bought."],
        ["Passwords are not mentioned.", "The suggested books had sat on the library's shelves, so it owns them.", "Speed is not mentioned."],
        ["Switching off changes whose loans are used, not what the site costs.", "It is about consent, not about whether a suggestion is good.", "The number of loans is not limited by the feature."]],
    "Field Eye": [
        ["Nothing is weighed; the program compares photographs.", "The program was given labeled photographs, not rules written by farmers.", "The program marks patches before anyone reports disease."],
        ["The passage says nothing about giving up inspections.", "Prices are not mentioned.", "The maps help to treat disease; they do not keep it from reaching a field."],
        ["The passage does not mention the time of day.", "Farmers do not enter data; the drone takes the photographs.", "The trouble is what the photographs show, wheat of one region, not how many are healthy."],
        ["More flights give more images of the same plants, and the program would misjudge those too.", "Who sees the maps has no effect on the mistakes.", "A sharper or faster picture of a yellowish leaf is still a yellowish leaf."],
        ["Storage is not a concern about sharing.", "Nothing suggests that the program depends on one member.", "Members spray less than before, and sharing maps does not change that."]],
    "High Water": [
        ["Where data is stored has nothing to do with who supplies it.", "Donations are not mentioned.", "It was built by a volunteer group, and who writes the code is not the point."],
        ["The rule limits what turns red, not who can look.", "Waiting for three reports does not make a map load faster.", "The city's sensors are not on most of these streets."],
        ["The site reports on water. It does not hold it back.", "The sensors still cover the main roads. The map added the others.", "Reports come in during a storm, not before it."],
        ["That could be true, but the passage does not say so.", "The city used the map to send crews, so it did trust it.", "The passage does not say that three reports are seldom reached."],
        ["Without accounts there are no passwords to steal.", "Residents do report from smartphones.", "The map shows any street that is reported."]],
    "Ward Signal": [
        ["The program alerts the nurses; it does not take their place.", "Movement is recorded, but as one of the signs that a patient is getting worse.", "The patients are already in the hospital."],
        ["The earlier patients did not wear the sensor for this. Their records were used.", "Keeping records may be required, but that is not why known outcomes matter.", "The program scores readings. It does not suggest a treatment."],
        ["The passage does not speak of training. Too many alerts were the trouble.", "The nurses received too many alerts, not too few.", "On average, declines were noticed about two hours sooner."],
        ["No such rule is mentioned. The fault lies in the readings that go in.", "The number of nurses is not mentioned.", "Every patient is scored equally often, so that cannot explain a difference."],
        ["A program, not a nurse, looks through the readings, and this has nothing to do with the maker's servers.", "The passage does not say that the hospital has lost access to the scores.", "The sensor records every minute, asleep or awake."]],
    "Shortcut": [
        ["The app uses its users' phones, not schedules.", "No cameras are mentioned.", "Reports are typed in as well, but travel times are estimated from the phones."],
        ["The app worked as designed. The street names were right.", "The traffic came first. The residents' false reports were an answer to it.", "The makers did not foresee it, so it was not planned."],
        ["It is the other way around: drivers save time, and residents bear the traffic.", "The passage does not speak of money.", "The school asked for a guard because of the traffic, and drivers still have the shortcut."],
        ["The estimates were good: trips became four minutes shorter.", "They used the same reports as anyone else.", "The makers did find a way to give less weight to such reports."],
        ["The makers acted by themselves. The city is not asked.", "Residents can still use the app. Only some reports count for less.", "Reports are still accepted; they are weighed differently."]],
}


def _read_question(name, stim, prompt, right, wrong, why, set_id):
    def fn(rng, d):
        return text(rng, prompt, right, wrong, sub="reading_set",
                    why=why, est=90, tags=["computer_science", "reading", "passage-set:" + set_id], stim=stim,
                    qtype="passage_reading")
    fn.__name__ = name
    fn.__doc__ = prompt
    return fn


def reading_families():
    out = {"easy": [], "medium": [], "hard": []}
    for n, (tier, stim, questions) in enumerate(READ, 1):
        notes = READ_NOTES[stim["title"].split(" · ")[0]]
        assert [len(x) for x in notes] == [3] * 5, stim["title"]
        for k, ((prompt, right, wrong, why), because) in enumerate(zip(questions, notes), 1):
            out[tier].append(_read_question(f"cs_read{n}_q{k}", stim, prompt, right, list(zip(wrong, because)), why, f"csp-{n}"))
    return out


# --------------------------------------------------------------------------- the new topics

TITLES = {
    "csp_tracing": "Reading Programs: Values & Decisions",
    "csp_procedures": "Reading Programs: Lists & Procedures",
    "csp_robot": "Robot Programs",
    "csp_reading": "Reading: A Computing Innovation",
}

CODE_FAMILIES = {
    "csp_robot": [cp_robot, cp_robot_count, cp_robot_fix],
}

CARDS = {
    "csp_tracing": card(
        TITLES["csp_tracing"],
        "To read a program, be the computer: keep a note of every variable and change it one line at a time. Most "
        "mistakes come from doing two lines at once.",
        ["a ← a + b uses the old values on the right, then stores the result in a.",
         "An IF block runs only when its condition is true. With an ELSE, exactly one of the two blocks runs.",
         "REPEAT n TIMES runs its body n times; REPEAT UNTIL checks its condition before each pass.",
         "NOT reverses true and false. AND needs both sides true; OR needs at least one."],
        "x ← 7, y ← 7, p ← (x > y), q ← NOT p, DISPLAY(p), DISPLAY(q). Seven is not greater than seven, so p is false and q is true. The "
        "program displays false, then true."),
    "csp_procedures": card(
        TITLES["csp_procedures"],
        "A procedure is a named block that takes values in and may send one back with RETURN. A list holds values "
        "in order, and its first element is at index 1.",
        ["When a procedure is called, its parameters take the values in the call, in order.",
         "FOR EACH n IN list runs its body once for every element, first to last.",
         "RETURN ends the procedure and gives the value to the line that called it.",
         "INSERT shifts later elements right; REMOVE shifts them left; APPEND adds at the end."],
        "total([3, 8, 2]) starts sum at 0 and adds each element in turn: 3, then 11, then 13. It returns 13, and "
        "DISPLAY shows 13."),
    "csp_robot": card(
        TITLES["csp_robot"],
        "The exam's robot lives on a grid of squares. It can move one square forward or turn a quarter turn in "
        "place, and it can ask whether the square in some direction is open.",
        ["MOVE_FORWARD() moves one square the way the robot faces. ROTATE_LEFT() and ROTATE_RIGHT() turn it without moving.",
         "Left is counterclockwise as seen from above; right is clockwise.",
         "CAN_MOVE(direction) is true when the square in that direction is open and on the grid.",
         "If the robot tries to move into a blocked square or off the grid, it stays put and the program ends."],
        "A robot facing right runs REPEAT 2 TIMES { MOVE_FORWARD() }, ROTATE_LEFT(), MOVE_FORWARD(). It goes two "
        "squares right, turns to face up, and goes one square up."),
    "csp_reading": card(
        TITLES["csp_reading"],
        "One set on the exam describes a computing innovation and asks about its purpose, its data, and its effects. "
        "Read for four things: what it is for, what data goes in, who gains, and who could be harmed.",
        ["Purpose: what the innovation was made to do, not a side effect.",
         "Data: what is collected, what the program does with it, and what comes out.",
         "Effects can be unintended. A design that helps its users can burden other people.",
         "Privacy and bias are about data: what is stored and linked, and whom the data leaves out."],
        "A map built from residents' flood reports helps crews find flooded streets. It also shows more of the "
        "neighborhoods where many people have smartphones: the data leaves others out."),
}
