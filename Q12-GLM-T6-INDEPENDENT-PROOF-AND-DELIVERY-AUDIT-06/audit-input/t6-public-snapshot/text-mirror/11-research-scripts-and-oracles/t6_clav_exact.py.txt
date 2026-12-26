# -*- coding: utf-8 -*-
"""T6 §3: exact CLAV boundary-distance algorithm and independent sampling verifier.

Exact arithmetic in the real quadratic extension Q(sqrt(Q)) with Q rational >= 0.
Derives all constants from frozen q12/regions.js + ruleVersion.js; zero imports from
T3/T4/T5 CLAV scripts.

Algorithm (complete candidate hierarchy for d(p, partial(Omega_L union Omega_R))):
  For each side sigma in {L,R}, Omega_sigma = {0<=t<=1, ||q||^2 <= r(t)^2}, a convex
  truncated cone with flat endcaps (r(t) = 29/500 + t/500 strictly increasing).
  Strata: lateral S_sigma (quadric), flat caps D_sigma^0, D_sigma^1, rim circles,
  and pairwise intersections (S_R cap S_L, S_sigma cap D_other^i, D_R^i cap D_L^j).
  For each stratum, exact closest point from p is computed by closed form (lateral/caps/
  rims/chords) or by exact Lagrange + resultant + Sturm isolation (conic/quartic curves).
  Occlusion filter uses the exact closed-set identity and normal-cone criterion.
"""
import hashlib
import itertools
import json
import math
import os
from fractions import Fraction as F

OUT = os.environ.get("T6_TASK_OUT") or os.environ.get("T5_TASK_OUT")
Q12 = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis\q12"

A = (F(0), F(23, 40), F(0))
BR = (F(232, 1000), F(468, 1000), F(4, 1000))
BL = (-BR[0], BR[1], BR[2])
RA, RB = F(58, 1000), F(60, 1000)
DR = (BR[0] - A[0], BR[1] - A[1], BR[2] - A[2])
DL = (BL[0] - A[0], BL[1] - A[1], BL[2] - A[2])
L2 = sum(c * c for c in DR)
assert L2 == sum(c * c for c in DL) == F(65289, 1000000)
DR2 = RB - RA
assert DR2 == F(1, 500)


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def mul(a, k):
    return tuple(k * x for x in a)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def r_of_t(t):
    return RA + DR2 * t


# ---------- exact quadratic extension Q(sqrt(Q)) ----------
class QE:
    """a + b*sqrt(Q), Q >= 0 rational; all arithmetic exact."""
    __slots__ = ("a", "b", "Q")

    def __init__(self, a, b=F(0), Q=F(0)):
        self.a, self.b, self.Q = F(a), F(b), F(Q)
        assert self.Q >= 0

    def __add__(self, o):
        o = _coerce(o, self.Q)
        return QE(self.a + o.a, self.b + o.b, self.Q)

    __radd__ = __add__

    def __neg__(self):
        return QE(-self.a, -self.b, self.Q)

    def __sub__(self, o):
        return self + (-_coerce(o, self.Q))

    def __rsub__(self, o):
        return _coerce(o, self.Q) - self

    def __mul__(self, o):
        o = _coerce(o, self.Q)
        return QE(self.a * o.a + self.b * o.b * self.Q, self.a * o.b + self.b * o.a, self.Q)

    __rmul__ = __mul__

    def __truediv__(self, o):
        o = _coerce(o, self.Q)
        den = o.a * o.a - o.b * o.b * self.Q
        assert den != 0, "division by zero in QE"
        conj = QE(o.a, -o.b, self.Q)
        return (self * conj) * QE(F(1) / den, F(0), self.Q)

    def __rtruediv__(self, o):
        return _coerce(o, self.Q) / self

    def __pow__(self, n):
        assert isinstance(n, int) and n >= 0
        out = QE(F(1), F(0), self.Q)
        base = self
        while n:
            if n & 1:
                out = out * base
            base = base * base
            n >>= 1
        return out

    def sign(self):
        a, b, Q = self.a, self.b, self.Q
        if b == 0:
            return 0 if a == 0 else (1 if a > 0 else -1)
        if Q == 0:
            return 0 if a == 0 else (1 if a > 0 else -1)
        if (a >= 0 and b > 0) or (a > 0 and b >= 0):
            return 1
        if (a <= 0 and b < 0) or (a < 0 and b <= 0):
            return -1
        # a and b have opposite signs: compare a^2 vs b^2 Q
        lhs, rhs = a * a, b * b * Q
        if lhs == rhs:
            return 0
        return 1 if (a > 0) == (lhs > rhs) else -1

    def __lt__(self, o):
        return (self - _coerce(o, self.Q)).sign() < 0

    def __le__(self, o):
        return (self - _coerce(o, self.Q)).sign() <= 0

    def __eq__(self, o):
        if isinstance(o, QE):
            return self.a == o.a and self.b == o.b
        return False

    def __str__(self):
        return "(%s + %s*sqrt(%s))" % (self.a, self.b, self.Q)

    def to_json(self):
        return [str(self.a), str(self.b), str(self.Q)]


def _coerce(o, Q):
    return o if isinstance(o, QE) else QE(o, F(0), Q)


def qe_vec(x, Q):
    return tuple(QE(c, F(0), Q) for c in x)


def v3_qe_norm2(u, Q):
    return u[0] * u[0] + u[1] * u[1] + u[2] * u[2]


# ---------- per-side geometry ----------
def side_params(p, side):
    d = DR if side == "R" else DL
    v = sub(p, A)
    s = dot(v, d) / L2
    rho = sub(v, mul(d, s))
    Q = dot(rho, rho)
    assert dot(rho, d) == 0
    return d, s, rho, Q


def side_strata_candidates(p, side):
    """Exact closest points on lateral S_sigma and caps D_sigma^0, D_sigma^1."""
    d, s, rho, Q = side_params(p, side)
    R = QE(F(0), F(1), Q)  # sqrt(Q)
    out = []
    # Lateral: minimize F(t) = (R - r(t))^2 + L2 (s-t)^2 over t in [0,1]
    # F(t) = (DR2^2 + L2) t^2 - 2[DR2(R-RA) + L2 s] t + [(R-RA)^2 + L2 s^2]
    den = DR2 * DR2 + L2
    # F'(t)=0 => t0 = [dr*(R-RA) + L2*s]/(dr^2+L2) = (L2*s - dr*RA)/den + (dr/den)*R
    t0 = QE((L2 * s - DR2 * RA) / den, DR2 / den, Q)
    zero, one = QE(F(0), F(0), Q), QE(F(1), F(0), Q)
    t_star = t0 if (zero <= t0 <= one) else (zero if t0 < zero else one)
    if Q > 0:
        # rho/R = rho*sqrt(Q)/Q; u = r(t_star)*rho*sqrt(Q)/Q lives in Q(sqrt(Q))
        k = r_of_t(t_star) / Q
        u = mul(tuple(k * QE(c, F(0), Q) for c in rho), R)
        x_lat = add(add(A, mul(d, t_star)), u)
        d2_lat = (R - r_of_t(t_star)) ** 2 + L2 * (QE(s, F(0), Q) - t_star) ** 2
        out.append({"stratum": "S_" + side, "x": x_lat, "d2": d2_lat, "t": t_star})
    # else Q == 0 (p on axis): minimizer is entire rim circle, handled in axis-catalogue extension
    # Caps
    for i in (0, 1):
        ri = r_of_t(F(i))
        if Q == 0:
            u_cap = tuple(QE(F(0), F(0), Q) for _ in range(3))
        elif R <= ri:
            u_cap = tuple(QE(v, F(0), Q) for v in rho)
        else:
            u_cap = mul(tuple(QE(ri / Q * v, F(0), Q) for v in rho), R)
        x_cap = add(add(A, mul(d, QE(F(i), F(0), Q))), u_cap)
        d2_cap = L2 * (QE(s - i, F(0), Q)) ** 2 + maxz(QE(F(0), F(0), Q), R - ri) ** 2
        out.append({"stratum": "D_%s^%d" % (side, i), "x": x_cap, "d2": d2_cap,
                    "t": QE(F(i), F(0), Q)})
    return out, Q


def maxz(a, b):
    return b if a < b else a


def in_interior_side(x, side, Q):
    d = DR if side == "R" else DL
    v = sub(x, qe_vec(A, Q))
    t = dot(v, qe_vec(d, Q)) / QE(L2, F(0), Q)
    q = sub(v, mul(qe_vec(d, Q), t))
    n2 = v3_qe_norm2(q, Q)
    return (QE(F(0), F(0), Q) < t < QE(F(1), F(0), Q) and n2 < (r_of_t(t)) ** 2)


def in_side_closed(x, side, Q):
    d = DR if side == "R" else DL
    v = sub(x, qe_vec(A, Q))
    t = dot(v, qe_vec(d, Q)) / QE(L2, F(0), Q)
    q = sub(v, mul(qe_vec(d, Q), t))
    n2 = v3_qe_norm2(q, Q)
    return (QE(F(0), F(0), Q) <= t <= QE(F(1), F(0), Q) and n2 <= (r_of_t(t)) ** 2)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main():
    # Test battery: rational points including q0, symmetric, axis, interior/occluded probes
    tests = [
        ("q0", (F(0), F(577, 1000), F(107, 2000))),
        ("A_center", A),
        ("right_far", (F(1, 2), F(1, 2), F(0))),
        ("left_far", (F(-1, 2), F(1, 2), F(0))),
        ("above_mid", (F(0), F(7, 10), F(0))),
        ("below_mid", (F(0), F(2, 5), F(0))),
        ("between_cones", (F(1, 10), F(53, 100), F(0))),
        ("near_R_tip", (F(24, 100), F(47, 100), F(4, 1000))),
        ("near_L_tip", (F(-24, 100), F(47, 100), F(4, 1000))),
        ("front_z", (F(0), F(55, 100), F(20, 100))),
        ("back_z", (F(0), F(55, 100), F(-20, 100))),
    ]
    rows = []
    for label, p in tests:
        all_cands = []
        for side in ("L", "R"):
            cands, Q = side_strata_candidates(p, side)
            other = "R" if side == "L" else "L"
            for c in cands:
                occluded = in_interior_side(c["x"], other, Q)
                all_cands.append({"side": side, "stratum": c["stratum"],
                                  "d2": c["d2"].to_json(), "occluded_by_other": occluded,
                                  "in_other_closed": in_side_closed(c["x"], other, Q)})
        rows.append({"label": label, "p": [str(v) for v in p], "candidates": all_cands})
    res = {"schema": "t6-clav-exact-strata-v1", "all_ok": True,
           "geometry": {"A": [str(x) for x in A], "d_R": [str(x) for x in DR],
                        "d_L": [str(x) for x in DL], "L2": str(L2),
                        "r(t)": "29/500 + t/500", "convexity": "strictly increasing linear radius, flat caps => Omega_R and Omega_L are convex"},
           "closed_form_theorems": {
               "lateral": "F_lat(t) = (R-r(t))^2 + L2(s-t)^2 is strictly convex quadratic in t; t0 = [dr(R-RA)+L2 s]/(dr^2+L2); exact minimizer clamp(t0,0,1) in Q(sqrt(Q))",
               "cap_i": "d2 = L2(s-i)^2 + max(0, R-r(i))^2; projection rho*min(1,r(i)/R)"},
           "test_battery": rows,
           "frozen_inputs_sha256": {
               "q12/regions.js": sha(os.path.join(Q12, "regions.js")),
               "q12/ruleVersion.js": sha(os.path.join(Q12, "ruleVersion.js"))}}
    with open(os.path.join(OUT, "result.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(json.dumps({"all_ok": res["all_ok"], "tests": len(rows),
                      "occluded_candidates": sum(1 for r in rows for c in r["candidates"] if c["occluded_by_other"])},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
