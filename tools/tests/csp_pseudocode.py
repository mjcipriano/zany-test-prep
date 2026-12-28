"""An interpreter for the pseudocode of the AP Computer Science Principles exam reference sheet.

Written for the tests: it reads a listing as a student does and shares no code with the generators.
Lists start at index 1, an index outside a list ends the program with an error, assignment copies a
list, REPEAT UNTIL tests before each pass, RANDOM and INPUT take their values from the caller, and
the robot stops the program when it is told to move into a blocked square or off the grid.
"""
from __future__ import annotations

import re
from fractions import Fraction

TOKEN = re.compile(r'\s*("[^"]*"|\d+\.\d+|\d+|[A-Za-z_]\w*|[←=≠<>≤≥+\-−*/()\[\],])')


class ProgramError(Exception):
    """The program stops with an error, as for list[0]."""


class Endless(Exception):
    """The program did not end in a very large number of steps."""


class _Return(Exception):
    def __init__(self, value):
        self.value = value


def tokens(text):
    out, at = [], 0
    text = text.rstrip()
    while at < len(text):
        m = TOKEN.match(text, at)
        if not m:
            raise SyntaxError(f"cannot read {text[at:]!r}")
        out.append(m.group(1))
        at = m.end()
    return out


class Machine:
    def __init__(self, *, inputs=(), random=None, procedures=None, robot=None, limit=20000, **values):
        self.vars = {k: list(v) if isinstance(v, list) else v for k, v in values.items()}
        self.inputs, self.random = list(inputs), random
        self.extra, self.robot = dict(procedures or {}), robot
        self.screen, self.procs, self.steps, self.limit = [], {}, 0, limit

    # ---- statements
    def run(self, listing):
        lines = [x.strip() for x in (listing.split("\n") if isinstance(listing, str) else listing) if x.strip()]
        block, at = self._block(lines, 0, top=True)
        assert at == len(lines), lines[at:]
        try:
            self._go(block, self.vars)
        except _Return:
            raise ProgramError("RETURN outside a procedure") from None
        return self.screen

    def _block(self, lines, at, top=False):
        """Statements up to the closing brace, as (kind, ...) tuples."""
        out = []
        while at < len(lines):
            line = lines[at]
            if line == "}":
                assert not top, "a closing brace without a block"
                return out, at + 1
            head = None
            for kind, pattern in (("proc", r"PROCEDURE (\w+)\((.*)\)"), ("until", r"REPEAT UNTIL\((.*)\)"), ("times", r"REPEAT (.*) TIMES"),
                                  ("each", r"FOR EACH (\w+) IN (.*)"), ("if", r"IF\((.*)\)"), ("else", r"ELSE")):
                if m := re.fullmatch(pattern, line):
                    head = (kind, *m.groups())
                    break
            if head:
                assert lines[at + 1] == "{", f"no block after {line!r}"
                body, at = self._block(lines, at + 2)
                if head[0] == "else":
                    assert out and out[-1][0] == "if" and len(out[-1]) == 3, "ELSE without IF"
                    out[-1] = (*out[-1], body)
                else:
                    out.append((*head, body))
            else:
                out.append(("do", tokens(line)))
                at += 1
        assert top, "a block is not closed"
        return out, at

    def _tick(self):
        self.steps += 1
        if self.steps > self.limit:
            raise Endless

    def _go(self, block, env):
        for st in block:
            self._tick()
            kind = st[0]
            if kind == "proc":
                self.procs[st[1]] = ([p.strip() for p in st[2].split(",") if p.strip()], st[3])
            elif kind == "if":
                if self._bool(st[1], env):
                    self._go(st[2], env)
                elif len(st) == 4:
                    self._go(st[3], env)
            elif kind == "times":
                n = self.value(st[1], env)
                if n != int(n):
                    raise ProgramError("a loop needs a whole number of passes")
                for _ in range(int(n)):
                    self._tick()
                    self._go(st[2], env)
            elif kind == "until":
                while not self._bool(st[1], env):
                    self._tick()
                    self._go(st[2], env)
            elif kind == "each":
                for item in list(self.value(st[2], env)):
                    self._tick()
                    env[st[1]] = item
                    self._go(st[3], env)
            else:
                self._do(st[1], env)

    def _do(self, t, env):
        if "←" in t:
            at = t.index("←")
            left, value = t[:at], self._all(t[at + 1:], env)
            value = list(value) if isinstance(value, list) else value
            if len(left) == 1:
                env[left[0]] = value
            else:
                assert left[1] == "[" and left[-1] == "]", left
                xs, i = self._name(left[0], env), self._all(left[2:-1], env)
                self._inside(xs, i)
                xs[int(i) - 1] = value
        elif t[0] == "RETURN":
            raise _Return(self._all(t[2:-1], env) if len(t) > 3 else None)
        else:
            self._all(t, env, statement=True)

    # ---- expressions
    def value(self, text, env=None):
        return self._all(tokens(text), self.vars if env is None else env)

    def _bool(self, text, env):
        v = self.value(text, env)
        assert isinstance(v, bool), f"{text!r} is not true or false"
        return v

    def _all(self, t, env, statement=False):
        self.t, saved = (list(t), 0), getattr(self, "t", None)
        v = self._or(env)
        assert self.t[1] == len(self.t[0]), f"cannot read all of {' '.join(t)}"
        self.t = saved
        assert statement or v is not None, "a procedure without RETURN is used as a value"
        return v

    def _peek(self):
        t, at = self.t
        return t[at] if at < len(t) else None

    def _take(self, want=None):
        t, at = self.t
        assert at < len(t) and want in (None, t[at]), f"expected {want} in {' '.join(t)}"
        self.t = (t, at + 1)
        return t[at]

    def _or(self, env):
        v = self._and(env)
        while self._peek() == "OR":
            self._take()
            w = self._and(env)
            v = self._truth(v) or self._truth(w)
        return v

    def _and(self, env):
        v = self._not(env)
        while self._peek() == "AND":
            self._take()
            w = self._not(env)
            v = self._truth(v) and self._truth(w)
        return v

    @staticmethod
    def _truth(v):
        assert isinstance(v, bool), v
        return v

    def _not(self, env):
        if self._peek() == "NOT":
            self._take()
            return not self._truth(self._not(env))
        return self._compare(env)

    def _compare(self, env):
        v = self._sum(env)
        if self._peek() in ("=", "≠", "<", ">", "≤", "≥"):
            op, w = self._take(), self._sum(env)
            return {"=": v == w, "≠": v != w}[op] if op in "=≠" else {"<": v < w, ">": v > w, "≤": v <= w, "≥": v >= w}[op]
        return v

    def _sum(self, env):
        v = self._product(env)
        while self._peek() in ("+", "-", "−"):
            op, w = self._take(), self._product(env)
            if v is None or w is None:
                raise ProgramError("a procedure without RETURN gives no value")
            v = v + w if op == "+" else v - w
        return v

    def _product(self, env):
        v = self._atom(env)
        while self._peek() in ("*", "/", "MOD"):
            op, w = self._take(), self._atom(env)
            if op != "*" and w == 0:
                raise ProgramError("division by zero")
            if op == "MOD":
                if v != int(v) or v < 0:
                    raise ProgramError("MOD needs whole numbers")
            v = v * w if op == "*" else Fraction(v) / w if op == "/" else v % w
        return v

    def _atom(self, env):
        t = self._take()
        if t in ("-", "−"):
            return -self._atom(env)
        if t == "(":
            v = self._or(env)
            self._take(")")
            return v
        if t == "[":
            out = []
            while self._peek() != "]":
                out.append(self._or(env))
                if self._peek() == ",":
                    self._take()
            self._take("]")
            return out
        if t[0] == '"':
            return t[1:-1]
        if t[0].isdigit():
            return Fraction(t)
        if t in ("true", "false"):
            return t == "true"
        if t in ("forward", "backward", "left", "right"):
            return t
        if self._peek() == "(":
            self._take()
            args = []
            while self._peek() != ")":
                args.append(self._or(env))
                if self._peek() == ",":
                    self._take()
            self._take(")")
            return self._call(t, args)
        v = self._name(t, env)
        while self._peek() == "[":
            self._take()
            i = self._or(env)
            self._take("]")
            self._inside(v, i)
            v = v[int(i) - 1]
        return v

    def _name(self, name, env):
        if name in env:
            return env[name]
        if name in self.vars:
            return self.vars[name]
        raise ProgramError(f"{name} has no value")

    @staticmethod
    def _inside(xs, i, extra=0):
        if not isinstance(xs, list) or i != int(i) or not 1 <= i <= len(xs) + extra:
            raise ProgramError("index out of range")

    # ---- procedures
    def _call(self, name, args):
        self._tick()
        if name in self.procs:
            params, body = self.procs[name]
            assert len(params) == len(args), f"{name} takes {len(params)} arguments"
            saved = self.t
            try:
                self._go(body, dict(zip(params, (list(a) if isinstance(a, list) else a for a in args))))
            except _Return as r:
                return r.value
            finally:
                self.t = saved
            return None
        if name in self.extra:
            return self.extra[name](*args)
        if name == "DISPLAY":
            (v,) = args
            assert v is not None, "DISPLAY of a procedure without RETURN"
            self.screen.append(show(v))
        elif name == "INPUT":
            return self.inputs.pop(0)
        elif name == "RANDOM":
            a, b = args
            return self.random(int(a), int(b))
        elif name == "LENGTH":
            return len(args[0])
        elif name == "APPEND":
            args[0].append(args[1])
        elif name == "INSERT":
            self._inside(args[0], args[1], extra=1)
            args[0].insert(int(args[1]) - 1, args[2])
        elif name == "REMOVE":
            self._inside(args[0], args[1])
            del args[0][int(args[1]) - 1]
        elif self.robot and name in ("MOVE_FORWARD", "ROTATE_LEFT", "ROTATE_RIGHT", "CAN_MOVE"):
            return self.robot.do(name, *args)
        else:
            raise ProgramError(f"no procedure is called {name}")
        return None


def show(v):
    """A value as DISPLAY prints it."""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, list):
        return "[" + ", ".join(show(x) for x in v) + "]"
    if isinstance(v, (int, Fraction)):
        return f"{float(v):g}".replace("-", "−") if v != int(v) else str(int(v)).replace("-", "−")
    return str(v)


class Robot:
    """A grid drawn with a triangle for the robot, filled squares for blocked ones and a shaded goal."""
    WAYS = {"▲": (-1, 0), "▶": (0, 1), "▼": (1, 0), "◀": (0, -1)}
    NAMES = {(-1, 0): "up", (0, 1): "right", (1, 0): "down", (0, -1): "left"}

    def __init__(self, grid):
        self.cells = [row.split() for row in grid.split("\n")]
        assert len({len(r) for r in self.cells}) == 1
        spots = {(r, c): x for r, row in enumerate(self.cells, 1) for c, x in enumerate(row, 1)}
        assert set(spots.values()) <= {"·", "■", "░", *self.WAYS}
        (self.at, sign), = [(k, x) for k, x in spots.items() if x in self.WAYS]
        self.way, self.moves = self.WAYS[sign], 0
        self.free = {k for k, x in spots.items() if x != "■"}
        self.goal = next((k for k, x in spots.items() if x == "░"), None)

    def do(self, name, *args):
        r, c = self.way
        if name == "ROTATE_LEFT":
            self.way = (-c, r)
        elif name == "ROTATE_RIGHT":
            self.way = (c, -r)
        elif name == "CAN_MOVE":
            dr, dc = {"forward": (r, c), "backward": (-r, -c), "left": (-c, r), "right": (c, -r)}[args[0]]
            return (self.at[0] + dr, self.at[1] + dc) in self.free
        else:
            ahead = (self.at[0] + r, self.at[1] + c)
            if ahead not in self.free:
                raise ProgramError("the robot cannot move there")
            self.at, self.moves = ahead, self.moves + 1
        return None

    def says(self):
        return f"Row {self.at[0]}, column {self.at[1]}, facing {self.NAMES[self.way]}"


def display(listing, **given):
    """What a program shows, its values separated by spaces."""
    return " ".join(Machine(**given).run(listing))
