"""Pure-Python expression tools for the symbolic-regression pipeline (no numpy needed, so CI can test them).

* parse()       : PySR equation strings ("(F_prev * 0.5) + exp(W_prev)") -> small tree
* dims()        : independent unit check (safeguard 1). Constants are unit wildcards, as in PySR's default
                  (dimensionless_constants_only = False): a bare number may carry whatever unit makes the formula
                  consistent, but unlike quantities may never be added, and exp/log/sin/... need dimensionless input.
* evaluate()    : evaluate a tree on floats (math) or arrays (pass lib=numpy), optionally with replaced constants
* constants()   : the fitted numbers in the tree, in order, so they can be refitted
* complexity()  : node count (PySR's default complexity measure)
"""
from __future__ import annotations

import math
import re
from fractions import Fraction

WILD = "WILD"  # unit wildcard (a bare constant, or anything multiplied by one)

UNARY_SAME = {"abs", "neg"}
UNARY_POWER = {"sqrt": Fraction(1, 2), "square": Fraction(2), "cube": Fraction(3)}
UNARY_DIMLESS = {"exp", "log", "log10", "log2", "log1p", "sin", "cos", "tan", "tanh", "sinh", "cosh", "atan"}


class DimError(ValueError):
    pass


_TOKEN = re.compile(r"\s*(?:(\d+\.\d*(?:[eE][+-]?\d+)?|\.\d+(?:[eE][+-]?\d+)?|\d+(?:[eE][+-]?\d+)?)|([A-Za-z_][A-Za-z_0-9]*)|(\*\*|[-+*/^(),]))")


def tokenize(s: str) -> list[tuple[str, str]]:
    out, pos = [], 0
    s = s.strip()
    while pos < len(s):
        m = _TOKEN.match(s, pos)
        if not m or m.end() == pos:
            raise ValueError(f"cannot parse {s[pos:]!r}")
        num, name, op = m.groups()
        if num is not None:
            out.append(("num", num))
        elif name is not None:
            out.append(("name", name))
        else:
            out.append(("op", "^" if op == "**" else op))
        pos = m.end()
    return out


class _Parser:
    def __init__(self, toks):
        self.t, self.i, self.nconst = toks, 0, 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else (None, None)

    def take(self, val=None):
        tok = self.peek()
        if val is not None and tok[1] != val:
            raise ValueError(f"expected {val!r}, got {tok[1]!r}")
        self.i += 1
        return tok

    def expr(self):
        node = self.term()
        while self.peek()[1] in ("+", "-"):
            op = self.take()[1]
            node = ("bin", op, node, self.term())
        return node

    def term(self):
        node = self.unary()
        while self.peek()[1] in ("*", "/"):
            op = self.take()[1]
            node = ("bin", op, node, self.unary())
        return node

    def unary(self):
        if self.peek()[1] == "-":
            self.take()
            return ("fn", "neg", self.unary())
        if self.peek()[1] == "+":
            self.take()
            return self.unary()
        return self.power()

    def power(self):
        base = self.atom()
        if self.peek()[1] == "^":
            self.take()
            return ("bin", "^", base, self.unary())  # right-associative
        return base

    def atom(self):
        kind, val = self.take()
        if kind == "num":
            node = ("num", float(val), self.nconst)
            self.nconst += 1
            return node
        if kind == "name":
            if self.peek()[1] == "(":
                self.take("(")
                arg = self.expr()
                self.take(")")
                return ("fn", val, arg)
            if val in ("Inf", "inf"):
                return ("num", math.inf, None)
            return ("var", val)
        if val == "(":
            node = self.expr()
            self.take(")")
            return node
        raise ValueError(f"unexpected token {val!r}")


def parse(s: str):
    p = _Parser(tokenize(s))
    node = p.expr()
    if p.i != len(p.t):
        raise ValueError(f"trailing tokens in {s!r}")
    return node


# ---------------------------------------------------------------- units
def _norm(d: dict) -> dict:
    return {k: Fraction(v) for k, v in d.items() if Fraction(v) != 0}


def _combine(a: dict, b: dict, sign: int) -> dict:
    out = dict(a)
    for k, v in b.items():
        out[k] = out.get(k, Fraction(0)) + sign * v
    return _norm(out)


def _scale(a: dict, f: Fraction) -> dict:
    return _norm({k: v * f for k, v in a.items()})


def dims(node, var_dims: dict):
    """Unit of the tree: a dict {base: exponent} (empty = dimensionless) or WILD. Raises DimError when inconsistent."""
    kind = node[0]
    if kind == "num":
        return WILD
    if kind == "var":
        if node[1] not in var_dims:
            raise DimError(f"unknown variable {node[1]}")
        return _norm(var_dims[node[1]])
    if kind == "fn":
        name, a = node[1], dims(node[2], var_dims)
        if name in UNARY_SAME:
            return a
        if name in UNARY_POWER:
            return WILD if a == WILD else _scale(a, UNARY_POWER[name])
        if name in UNARY_DIMLESS:
            if a != WILD and a:
                raise DimError(f"{name}() of a quantity with units {a}")
            return {}
        raise DimError(f"unknown function {name}")
    op, l, r = node[1], dims(node[2], var_dims), dims(node[3], var_dims)
    if op in "+-":
        if l == WILD:
            return r
        if r == WILD:
            return l
        if l != r:
            raise DimError(f"adding unlike units {l} and {r}")
        return l
    if op in "*/":
        if l == WILD or r == WILD:
            return WILD
        return _combine(l, r, 1 if op == "*" else -1)
    if op == "^":
        if r != WILD and r:
            raise DimError("exponent with units")
        if l == WILD or not l:
            return WILD if l == WILD else {}
        if node[3][0] == "num":
            return _scale(l, Fraction(node[3][1]).limit_denominator(1000))
        raise DimError("quantity with units raised to a non-literal power")
    raise DimError(f"unknown operator {op}")


def units_ok(node, var_dims: dict, target_dims: dict) -> bool:
    try:
        d = dims(node, var_dims)
    except DimError:
        return False
    return d == WILD or d == _norm(target_dims)


# ---------------------------------------------------------------- evaluation
class _MathLib:
    exp = staticmethod(lambda x: math.exp(x) if x < 700 else math.inf)
    log = staticmethod(lambda x: math.log(x) if x > 0 else math.nan)
    log10 = staticmethod(lambda x: math.log10(x) if x > 0 else math.nan)
    log2 = staticmethod(lambda x: math.log2(x) if x > 0 else math.nan)
    log1p = staticmethod(lambda x: math.log1p(x) if x > -1 else math.nan)
    sqrt = staticmethod(lambda x: math.sqrt(x) if x >= 0 else math.nan)
    sin, cos, tan, tanh, sinh, cosh, atan = math.sin, math.cos, math.tan, math.tanh, math.sinh, math.cosh, math.atan
    abs = staticmethod(abs)


def evaluate(node, env: dict, params=None, lib=None):
    lib = lib or _MathLib
    kind = node[0]
    if kind == "num":
        return node[1] if params is None or node[2] is None else params[node[2]]
    if kind == "var":
        return env[node[1]]
    if kind == "fn":
        a = evaluate(node[2], env, params, lib)
        name = node[1]
        if name == "neg":
            return -a
        if name == "square":
            return a * a
        if name == "cube":
            return a * a * a
        return getattr(lib, name)(a)
    op = node[1]
    a, b = evaluate(node[2], env, params, lib), evaluate(node[3], env, params, lib)
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    if op == "/":
        return a / b
    return a ** b


def constants(node) -> list[float]:
    out = []

    def walk(n):
        if n[0] == "num":
            if n[2] is not None:
                out.append((n[2], n[1]))
        elif n[0] == "fn":
            walk(n[2])
        elif n[0] == "bin":
            walk(n[2])
            walk(n[3])
    walk(node)
    return [v for _, v in sorted(out)]


def variables(node) -> set[str]:
    if node[0] == "var":
        return {node[1]}
    if node[0] == "fn":
        return variables(node[2])
    if node[0] == "bin":
        return variables(node[2]) | variables(node[3])
    return set()


def complexity(node) -> int:
    if node[0] in ("num", "var"):
        return 1
    if node[0] == "fn":
        return (0 if node[1] == "neg" else 1) + complexity(node[2])
    return 1 + complexity(node[2]) + complexity(node[3])
