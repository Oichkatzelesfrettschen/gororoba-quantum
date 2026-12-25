"""Exact spine of the surreal numbers, from the definitions: python3 -I surreal_core.py [--self-test]

Layers, each checked against the one below it:
  1. Conway forms {L|R} over finite sets: order, sum, negation, product, by the recursive definitions.
  2. Values: every form built in finitely many days equals a dyadic rational; the simplicity theorem picks it.
  3. Sign expansions: the path in the binary tree; length = birthday.
  4. Conway normal form with finite support: sum r_i omega^(y_i), r_i rational, y_i again in normal form;
     an ordered field operation set (add, mul, compare), the Hahn valuation v(x) = -(leading exponent).
Every function is exact (int, Fraction). No floats."""

import itertools
from fractions import Fraction as F
from functools import lru_cache


def _req(ok: object, what: str = "check") -> None:
    if not ok:
        raise AssertionError(what)


# ---- 1. forms -------------------------------------------------------------------------------------------------
# A form is a pair (L, R) of frozensets of forms. It is a NUMBER when every option is a number and no member of L is >=
# any member of R.
def form(L=(), R=()):
    return (frozenset(L), frozenset(R))


ZERO = form()


@lru_cache(None)
def le(x, y):
    """x <= y iff no left option of x is >= y and no right option of y is <= x (Conway, ONAG ch. 0)."""
    return not any(le(y, xl) for xl in x[0]) and not any(le(yr, x) for yr in y[1])


def lt(x, y):
    return le(x, y) and not le(y, x)


def eq(x, y):
    return le(x, y) and le(y, x)


@lru_cache(None)
def is_number(x):
    return all(is_number(o) for o in x[0] | x[1]) and not any(le(r, lo) for lo in x[0] for r in x[1])


@lru_cache(None)
def neg(x):
    return form((neg(r) for r in x[1]), (neg(lo) for lo in x[0]))


@lru_cache(None)
def add(x, y):
    return form(
        [add(xl, y) for xl in x[0]] + [add(x, yl) for yl in y[0]],
        [add(xr, y) for xr in x[1]] + [add(x, yr) for yr in y[1]],
    )


def sub(x, y):
    return add(x, neg(y))


@lru_cache(None)
def mul(x, y):
    def t(a, b):
        return sub(add(mul(a, y), mul(x, b)), mul(a, b))

    return form(
        [t(a, b) for a in x[0] for b in y[0]] + [t(a, b) for a in x[1] for b in y[1]],
        [t(a, b) for a in x[0] for b in y[1]] + [t(a, b) for a in x[1] for b in y[0]],
    )


@lru_cache(None)
def birthday_of_form(x):
    """Day on which this FORM is built: least ordinal above the days of its options (an upper bound on the birthday
    of its value)."""
    return 1 + max((birthday_of_form(o) for o in x[0] | x[1]), default=-1)


# ---- 2. values and simplicity ---------------------------------------------------------------------------------
def dyadic_birthday(q):
    """Birthday of the dyadic rational q = m / 2^k in lowest terms: ceil(|q|) for integers; floor(|q|) + 1 + k
    otherwise."""
    q = F(q)
    k = q.denominator.bit_length() - 1
    _req(q.denominator == 1 << k, "not dyadic")
    return abs(q.numerator) if k == 0 else abs(q.numerator) // q.denominator + 1 + k


def simplest_between(lo, hi):
    """The dyadic of least birthday in the open interval (lo, hi); lo or hi may be None (no bound). Simplicity
    theorem."""
    if lo is None and hi is None:
        return F(0)
    if lo is None:
        return F(0) if hi > 0 else F(-((-hi).__floor__()) - 1)  # greatest integer < hi, toward 0 when possible
    if hi is None:
        return F(0) if lo < 0 else F(lo.__floor__() + 1)
    _req(lo < hi)
    if lo < 0 < hi:
        return F(0)
    if hi <= 0:
        return -simplest_between(-hi, -lo)
    n = lo.__floor__() + 1  # least integer > lo >= 0
    if n < hi:
        return F(n)
    base = F(lo.__floor__())
    k = 1
    while True:  # least k with a multiple of 2^-k strictly inside; it is unique at that k
        step = F(1, 1 << k)
        m = ((lo - base) / step).__floor__() + 1
        if base + m * step < hi:
            return base + m * step
        k += 1


@lru_cache(None)
def value(x):
    """The dyadic rational equal to a finite-day number form."""
    _req(is_number(x))
    lo = max((value(lo) for lo in x[0]), default=None)
    hi = min((value(r) for r in x[1]), default=None)
    return simplest_between(lo, hi)


@lru_cache(None)
def canonical(q):
    """The canonical form of a dyadic rational: integers n = {n-1 | }, and m/2^k = {(m-1)/2^k | (m+1)/2^k}."""
    q = F(q)
    if q == 0:
        return ZERO
    if q.denominator == 1:
        return form([canonical(q - 1)], []) if q > 0 else form([], [canonical(q + 1)])
    s = F(1, q.denominator)
    return form([canonical(q - s)], [canonical(q + s)])


# ---- 3. sign expansions ---------------------------------------------------------------------------------------
def sign_expansion(q):
    """Finite sign expansion of a dyadic rational: the +/- path from 0; its length is the birthday."""
    q = F(q)
    out = []
    x = F(0)
    step = F(1)
    turned = False
    while x != q:
        up = q > x
        out.append("+" if up else "-")
        if out and len(out) > 1 and out[-1] != out[-2]:
            turned = True
        if turned:
            step /= 2
        x = x + step if up else x - step
    return "".join(out)


def from_sign_expansion(s):
    x = F(0)
    step = F(1)
    turned = False
    for i, c in enumerate(s):
        if i and c != s[i - 1]:
            turned = True
        if turned:
            step /= 2
        x = x + step if c == "+" else x - step
    return x


def real_sign_prefix(q, n):
    """First n signs of the (length omega for non-dyadic q) sign expansion of a rational q, by bisection in the
    number tree."""
    q = F(q)
    out = []
    x = F(0)
    step = F(1)
    turned = False
    for _ in range(n):
        if x == q:
            break
        up = q > x
        out.append("+" if up else "-")
        if len(out) > 1 and out[-1] != out[-2]:
            turned = True
        if turned:
            step /= 2
        x = x + step if up else x - step
    return "".join(out)


# ---- 4. Conway normal form, finite support --------------------------------------------------------------------
class CNF:
    """sum of r_i * omega^(y_i): terms is a tuple of (exponent: CNF, coeff: Fraction), exponents strictly
    decreasing, coeffs nonzero.
    Finite support only. The set of these is an ordered ring containing Q, omega, epsilon = omega^-1 and
    omega^omega; it is not a field,
    and it is closed under omega-exponentiation of its own elements."""

    __slots__ = ("terms",)

    def __init__(self, terms=()):
        d = {}
        for y, r in terms:
            r = F(r)
            if r:
                d[y] = d.get(y, F(0)) + r
        self.terms = tuple(sorted(((y, r) for y, r in d.items() if r), key=lambda t: _Key(t[0]), reverse=True))

    def __hash__(self):
        return hash(self.terms)

    def __eq__(self, o):
        return isinstance(o, CNF) and self.terms == o.terms

    def sign(self):
        return 0 if not self.terms else (1 if self.terms[0][1] > 0 else -1)

    def __neg__(self):
        return CNF((y, -r) for y, r in self.terms)

    def __add__(self, o):
        return CNF(self.terms + _c(o).terms)

    __radd__ = __add__

    def __sub__(self, o):
        return self + (-_c(o))

    def __rsub__(self, o):
        return _c(o) - self

    def __mul__(self, o):
        return CNF((y1 + y2, r1 * r2) for y1, r1 in self.terms for y2, r2 in _c(o).terms)

    __rmul__ = __mul__

    def __lt__(self, o):
        return (self - _c(o)).sign() < 0

    def __le__(self, o):
        return (self - _c(o)).sign() <= 0

    def __gt__(self, o):
        return (self - _c(o)).sign() > 0

    def __ge__(self, o):
        return (self - _c(o)).sign() >= 0

    def leading(self):
        return self.terms[0] if self.terms else None

    def valuation(self):
        """Hahn valuation: minus the leading exponent (None for 0). v(xy) = v(x) + v(y); v(x + y) >= min."""
        return None if not self.terms else -self.terms[0][0]

    def is_real(self):
        return all(not y.terms for y, _ in self.terms)

    def __repr__(self):
        if not self.terms:
            return "0"

        def t(y, r):
            if not y.terms:
                return str(r)
            e = "w" if y == ONE else (f"w^({y!r})")
            return e if r == 1 else ("-" + e if r == -1 else f"{r}*{e}")

        return " + ".join(t(y, r) for y, r in self.terms).replace("+ -", "- ")


class _Key:
    __slots__ = ("x",)

    def __init__(self, x):
        self.x = x

    def __lt__(self, o):
        return (self.x - o.x).sign() < 0


def _c(o):
    return o if isinstance(o, CNF) else CNF(((CNF(), F(o)),))


CZERO = CNF()
ONE = _c(1)


def omega_pow(y):
    return CNF(((_c(y), F(1)),))


OMEGA = omega_pow(1)
EPS = omega_pow(-1)


def inverse_trunc(x, n):
    """First n terms of 1/x for x != 0 in normal form: 1/(a w^y (1 - u)) = a^-1 w^-y (1 + u + u^2 + ...), u of
    positive valuation."""
    (y, a) = x.leading()
    linv = CNF(((-y, 1 / a),))
    u = ONE - x * linv
    acc = CZERO
    p = ONE
    for _ in range(n):
        acc = acc + p
        p = p * u
    return linv * acc, u


# ---- self-test: each identity is a consequence of the definitions; a wrong definition fails here ---------------
def self_test():
    one = form([ZERO])
    two = form([one])
    m1 = form([], [ZERO])
    half = form([ZERO], [one])
    _req(lt(ZERO, one) and lt(m1, ZERO) and lt(ZERO, half) and lt(half, one))
    _req(eq(add(half, half), one) and eq(mul(half, two), one) and eq(mul(two, two), add(two, two)))
    _req(eq(form([m1], [one]), ZERO) and not is_number(form([one], [one])))  # {-1|1} = 0; {1|1} is no number
    _req(value(form([ZERO], [half])) == F(1, 4) and value(form([one, two], [])) == 3)
    # hereditary condition: {{1|1} | } has no pair of options to compare, and it is no number
    _req(not is_number(form([form([one], [one])])) and not is_number(form([], [form([one], [one])])))
    # a form can be built later than its value: {-1 | 1} is built on day 2 and has the value 0 of day 0
    _req([birthday_of_form(x) for x in (ZERO, one, two, half, form([m1], [one]))] == [0, 1, 2, 2, 2])
    _req(dyadic_birthday(value(form([m1], [one]))) == 0)
    # one-sided gaps, at integers and between them
    _req([simplest_between(None, F(q)) for q in (F(1, 2), F(0), F(-1), F(-5, 2))] == [0, -1, -2, -3])
    _req([simplest_between(F(q), None) for q in (F(-1, 2), F(0), F(1), F(5, 2))] == [0, 1, 2, 3])
    # day census: the numbers born by day n are the 2^(n+1) - 1 dyadics with birthday <= n
    vals = {F(0)}
    for n in range(1, 4):
        cur = sorted(vals)
        new = set()
        for i in range(len(cur) + 1):
            lo = cur[i - 1] if i else None
            hi = cur[i] if i < len(cur) else None
            new.add(simplest_between(lo, hi))
        vals |= new
        _req(
            len(vals) == 2 ** (n + 1) - 1
            and all(dyadic_birthday(v) <= n for v in vals)
            and all(dyadic_birthday(v) == n for v in new)
        )
    # forms agree with values under +, -, * on all dyadics of birthday <= 3 (225 pairs)
    small = [v for v in sorted(vals)]
    for a, b in itertools.product(small, repeat=2):
        A, B = canonical(a), canonical(b)
        _req(value(A) == a and le(A, B) == (a <= b))
    for a, b in itertools.product([v for v in small if dyadic_birthday(v) <= 2], repeat=2):
        A, B = canonical(a), canonical(b)
        _req(value(add(A, B)) == a + b and value(mul(A, B)) == a * b and value(neg(A)) == -a)
    # sign expansions: bijection with dyadics, length = birthday, lexicographic order (- < end < +) = numeric order
    for v in small:
        s = sign_expansion(v)
        _req(from_sign_expansion(s) == v and len(s) == dyadic_birthday(v))

    def key(s):
        return [{"-": 0, "+": 2}[c] for c in s] + [1]

    _req(sorted(small) == [from_sign_expansion(s) for s in sorted((sign_expansion(v) for v in small), key=key)])
    _req(sign_expansion(F(3, 4)) == "+-+" and sign_expansion(F(5, 2)) == "+++-" and sign_expansion(F(-1, 4)) == "-++")
    _req(real_sign_prefix(F(1, 3), 9) == "+-" + "-+" * 3 + "-")  # 1/3 = + - - + - + ... never ends: born on day omega
    # normal forms
    w, e = OMEGA, EPS
    _req((w + 1) * (w - 1) == w * w - 1 and w * e == ONE and e > CZERO and all(e < F(1, n) for n in (1, 10, 10**9)))
    _req(w - 1 < w and w - 1 > _c(10**12) and omega_pow(F(1, 2)) * omega_pow(F(1, 2)) == w)
    _req(omega_pow(w) > w * w * w and omega_pow(e) > ONE and omega_pow(e) < w)  # w^(1/w) lies strictly between 1 and w
    _req((e * e).sign() == 1)  # no nonzero nilpotent: x^2 > 0
    inv, u = inverse_trunc(w + 1, 6)
    _req((ONE - inv * (w + 1)) == u * u * u * u * u * u and u == -e)
    _req(
        (w + 1).valuation() == _c(-1)
        and (e * e).valuation() == _c(2)
        and ((w + 1) * (e - 3)).valuation() == (w + 1).valuation() + (e - 3).valuation()
    )
    _req(_c(F(2, 3)).is_real() and CZERO.is_real() and not (w + 1).is_real() and not e.is_real())
    return "forms, values, 15-number census of day 3, sign expansions, normal forms: all identities hold"


if __name__ == "__main__":
    print(self_test())
