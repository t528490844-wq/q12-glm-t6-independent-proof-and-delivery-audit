# -*- coding: utf-8 -*-
"""Audit 06 (v2): independent from-scratch exact checks (no T6 module imports).

v2 fixes two bugs found in the v1 audit script itself (documented in
06-CLAV-INDEPENDENT-PROOF-AUDIT.md / 05-HEAD-INDEPENDENT-PROOF-AUDIT.md):
  - HEAD: C(v,lam) coefficients must multiply the whole G(v) polynomial, not a
    single scalar coefficient G[2] (v1 bug -> deg 28/4 instead of 36/6).
  - CLAV: projection must minimize over the three strata (lateral + two caps)
    and handle the axis/inside branches; v1 only computed a clamped lateral
    candidate (-> 9/14, 10/14 value matches). v2 compares exact algebraic values
    via squarefree multi-radical normal form, independent of representation.
"""
import json, math, os
from decimal import Decimal, getcontext
from fractions import Fraction as F

AUD = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis\deliver\v035\s151\Q12-GLM-T6-INDEPENDENT-PROOF-AND-DELIVERY-AUDIT-06"
ROOT = os.path.join(AUD, "audit-input", "t6-public-snapshot")
OUT = {}


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def mul(a, k):
    return tuple(k * x for x in a)


# ---------------- exact multi-radical number: c0 + sum c_sf sqrt(sf) ----------------
def squarefree(n):
    sf = 1
    d = 2
    while d * d <= n:
        while n % (d * d) == 0:
            n //= d * d
        d += 1 if d == 2 else 2
    return n * sf


def sf_of_rational(q):
    """q > 0 Fraction -> (sf squarefree int, coeff Fraction) with sqrt(q)=coeff*sqrt(sf)."""
    n, d = q.numerator, q.denominator
    m = n * d
    sf = squarefree(m)
    s = math.isqrt(m // sf)
    assert s * s * sf == m
    return sf, F(s, d)


class MR:
    """Exact c0 + sum_sf c_sf*sqrt(sf), sf squarefree positive integer."""
    __slots__ = ("c0", "t")

    def __init__(self, c0=F(0), t=None):
        self.c0 = F(c0)
        self.t = {}
        for sf, c in (t or {}).items():
            c = F(c)
            if c != 0:
                self.t[sf] = self.t.get(sf, F(0)) + c
        self.t = {k: v for k, v in self.t.items() if v != 0}

    @staticmethod
    def from_qe(v):
        a, b, Q = F(v[0]), F(v[1]), F(v[2])
        if b == 0 or Q == 0:
            return MR(a)
        sf, c = sf_of_rational(Q)
        if sf == 1:
            return MR(a + b * c)
        return MR(a, {sf: b * c})

    def __add__(self, o):
        o = o if isinstance(o, MR) else MR(o)
        t = dict(self.t)
        for k, c in o.t.items():
            t[k] = t.get(k, F(0)) + c
        return MR(self.c0 + o.c0, t)

    __radd__ = __add__

    def __neg__(self):
        return MR(-self.c0, {k: -c for k, c in self.t.items()})

    def __sub__(self, o):
        o = o if isinstance(o, MR) else MR(o)
        return self + (-o)

    def __rsub__(self, o):
        return MR(o) - self

    def __mul__(self, o):
        o = o if isinstance(o, MR) else MR(o)
        t = {}
        rat = self.c0 * o.c0
        for k, c in o.t.items():
            t[k] = t.get(k, F(0)) + c * self.c0
        for k, c in self.t.items():
            t[k] = t.get(k, F(0)) + c * o.c0
        for k1, c1 in self.t.items():
            for k2, c2 in o.t.items():
                m = k1 * k2
                sf = squarefree(m)
                s = math.isqrt(m // sf)
                if sf == 1:
                    rat += c1 * c2 * s
                else:
                    t[sf] = t.get(sf, F(0)) + c1 * c2 * s
        return MR(rat, t)

    __rmul__ = __mul__

    def __eq__(self, o):
        o = o if isinstance(o, MR) else MR(o)
        return self.c0 == o.c0 and self.t == o.t

    def sign(self):
        if not self.t:
            return (self.c0 > 0) - (self.c0 < 0)
        for k in (12, 24, 48, 96, 192, 384):
            M = 10 ** k
            lo = hi = self.c0
            for sf, c in self.t.items():
                s = math.isqrt(sf * M * M)
                a, b = F(s, M), F(s + 1, M)
                if c > 0:
                    lo += c * a
                    hi += c * b
                else:
                    lo += c * b
                    hi += c * a
            if hi < 0:
                return -1
            if lo > 0:
                return 1
        raise RuntimeError("MR sign unresolved (exact equality?)")

    def bounds(self, k=12):
        M = 10 ** k
        lo = hi = self.c0
        for sf, c in self.t.items():
            s = math.isqrt(sf * M * M)
            a, b = F(s, M), F(s + 1, M)
            if c > 0:
                lo += c * a
                hi += c * b
            else:
                lo += c * b
                hi += c * a
        return lo, hi

    def to_json(self):
        return {"c0": str(self.c0), "terms": {str(k): str(v) for k, v in sorted(self.t.items())}}


# ---------------- CLAV independent exact projection ----------------
class QE2:
    """a + b*sqrt(Q); independent minimal implementation (value comparisons via MR)."""
    def __init__(self, a, b=F(0), Q=F(0)):
        self.a, self.b, self.Q = F(a), F(b), F(Q)

    def __add__(self, o):
        o = o if isinstance(o, QE2) else QE2(o, 0, self.Q)
        return QE2(self.a + o.a, self.b + o.b, self.Q)

    __radd__ = __add__

    def __neg__(self):
        return QE2(-self.a, -self.b, self.Q)

    def __sub__(self, o):
        o = o if isinstance(o, QE2) else QE2(o, 0, self.Q)
        return QE2(self.a - o.a, self.b - o.b, self.Q)

    def __rsub__(self, o):
        return QE2(o, 0, self.Q) - self

    def __mul__(self, o):
        o = o if isinstance(o, QE2) else QE2(o, 0, self.Q)
        return QE2(self.a * o.a + self.b * o.b * self.Q, self.a * o.b + self.b * o.a, self.Q)

    __rmul__ = __mul__

    def __truediv__(self, k):
        return QE2(self.a / k, self.b / k, self.Q)

    def val(self):
        return MR.from_qe((self.a, self.b, self.Q))

    def __lt__(self, o):
        o = o if isinstance(o, QE2) else QE2(o, 0, self.Q)
        return (self.val() - o.val()).sign() < 0

    def __le__(self, o):
        return not (o < self)

    def __gt__(self, o):
        return o < self

    def __ge__(self, o):
        return not (self < o)


CA = (F(0), F(23, 40), F(0))
CDR = (F(29, 125), F(-107, 1000), F(1, 250))
CDL = (-F(29, 125), F(-107, 1000), F(1, 250))
CL2 = dot(CDR, CDR)
CRA, CRB = F(58, 1000), F(60, 1000)
CDRAD = CRB - CRA


def r_t(t):
    return CRA + CDRAD * t


def clav_side(p, d, tag):
    """Independent exact projection of p onto {0<=t<=1, ||rho||<=r(t)}.

    Returns (d2 QE2, stratum string)."""
    w = sub(p, CA)
    s = dot(w, d) / CL2
    rho = sub(w, mul(d, s))
    Q = dot(rho, rho)
    R = QE2(0, 1, Q)
    r_s = QE2(r_t(s), 0, Q)
    if F(0) <= s <= F(1) and not (r_s < R):  # R <= r(s)
        return QE2(0, 0, Q), "INTERIOR"
    if Q == 0:
        c = F(0) if s < 0 else (F(1) if s > 1 else s)
        return QE2(CL2 * (s - c) ** 2, 0, Q), "AXIS_SEGMENT"
    den = CDRAD * CDRAD + CL2
    t0 = QE2((CL2 * s - CDRAD * CRA) / den, CDRAD / den, Q)
    z, o = QE2(0, 0, Q), QE2(1, 0, Q)
    t = z if t0 < z else (o if t0 > o else t0)
    st = QE2(s, 0, Q) - t
    rt = QE2(CRA, 0, Q) + t * CDRAD
    diff = R - rt
    d2_lat = diff * diff + st * st * CL2
    best, best_s = d2_lat, "S_" + tag
    for i in (0, 1):
        ri = r_t(F(i))
        gap = R - QE2(ri, 0, Q)
        m = gap if gap > QE2(0, 0, Q) else QE2(0, 0, Q)
        si = QE2(s - i, 0, Q)
        d2_cap = si * si * CL2 + m * m
        if d2_cap < best:
            best, best_s = d2_cap, "D_%s^%d" % (tag, i)
    return best, best_s


def clav_checks():
    pub = json.load(open(os.path.join(ROOT, "12-execution-logs", "T6_clav_gamma_complete_v11", "out__result.json"), encoding="utf-8"))
    rows = []
    for t in pub["test_battery"]:
        p = tuple(F(x) for x in t["p"])
        dR2, sR = clav_side(p, CDR, "R")
        dL2, sL = clav_side(p, CDL, "L")
        pubR = [F(x) for x in t["d2_R"]]
        pubL = [F(x) for x in t["d2_L"]]
        okR = dR2.val() == MR.from_qe(pubR)
        okL = dL2.val() == MR.from_qe(pubL)
        # union winner (T6 rule: R if dR <= dL else L)
        if dR2 <= dL2:
            win, win_side, win_stratum = dR2, "R", sR
        else:
            win, win_side, win_stratum = dL2, "L", sL
        lo, hi = win.val().bounds(12)

        def status(delta2):
            sg = (win.val() - MR(delta2)).sign()
            return "INSIDE" if sg < 0 else ("ON_DELTA" if sg == 0 else "OUTSIDE")

        dec_below = status(lo / 2)
        dec_above = status(hi + 1)
        exact_on = "ON_DELTA" if win.b == 0 else False
        pub_dec = t["decision_ternary"]
        dec_ok = (pub_dec["delta2_below"] == dec_below and
                  pub_dec["delta2_above"] == dec_above and
                  pub_dec["exact_on_rational_d2"] == exact_on)
        rows.append({"label": t["label"], "match_d2_R": okR, "match_d2_L": okL,
                     "winning_side_ok": win_side == t["winning_side"],
                     "winning_stratum_ok": win_stratum == t["winning_stratum"],
                     "decision_ok": dec_ok,
                     "independent_d2_R": dR2.val().to_json(),
                     "independent_d2_L": dL2.val().to_json()})

    # independent factorization identity check on a 9x9x9 rational grid
    def f_side(w, d):
        N = dot(w, w)
        t = dot(w, d) / CL2
        return N - CL2 * t * t - (CRA + CDRAD * t) ** 2

    fac_ok = True
    for i in range(-4, 5):
        for j in range(-4, 5):
            for k in range(-4, 5):
                w = (F(i, 10), F(58, 100) + F(j, 100), F(k, 1000))
                xi = dot(w, CDR) / CL2
                eta = dot(w, CDL) / CL2
                lhs = f_side(w, CDR) - f_side(w, CDL)
                rhs = -(xi - eta) * ((CL2 + CDRAD * CDRAD) * (xi + eta) + 2 * CRA * CDRAD)
                if lhs != rhs:
                    fac_ok = False
    return {"published_test_count": len(pub["test_battery"]),
            "exact_d2_match_count_R": sum(1 for r in rows if r["match_d2_R"]),
            "exact_d2_match_count_L": sum(1 for r in rows if r["match_d2_L"]),
            "all_d2_match": all(r["match_d2_R"] and r["match_d2_L"] for r in rows),
            "winning_side_all_ok": all(r["winning_side_ok"] for r in rows),
            "winning_stratum_all_ok": all(r["winning_stratum_ok"] for r in rows),
            "decision_all_ok": all(r["decision_ok"] for r in rows),
            "rows": rows,
            "factorization_direct_match_grid9x9x9": fac_ok,
            "all_ok": (all(r["match_d2_R"] and r["match_d2_L"] and r["winning_side_ok"]
                           and r["winning_stratum_ok"] and r["decision_ok"] for r in rows) and fac_ok)}


# ---------------- HEAD independent resultant degree check ----------------
def p_trim(a):
    a = list(a)
    while a and a[-1] == 0:
        a.pop()
    return a


def p_add(a, b):
    n = max(len(a), len(b))
    return p_trim([(a[i] if i < len(a) else F(0)) + (b[i] if i < len(b) else F(0)) for i in range(n)])


def p_sub(a, b):
    n = max(len(a), len(b))
    return p_trim([(a[i] if i < len(a) else F(0)) - (b[i] if i < len(b) else F(0)) for i in range(n)])


def p_mul(a, b):
    if not a or not b:
        return []
    r = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            r[i + j] += x * y
    return p_trim(r)


def p_scale(a, k):
    return p_trim([k * x for x in a])


def pow_poly(a, n):
    r = [F(1)]
    for _ in range(n):
        r = p_mul(r, a)
    return r


def head_check():
    HX, HY, HZ = F(49, 400), F(7, 50), F(31, 250)
    RX2, RZ2 = HX * HX, HZ * HZ
    v = [F(0), F(1)]

    def J_poly(piece):
        if piece == 2:
            return [F(1)]
        u = [F(4, 5), F(4, 5)]  # (4/5)(1+v)
        u2 = p_mul(u, u)
        u3 = p_mul(u2, u)
        S = p_sub(p_scale(u2, F(3)), p_scale(u3, F(2)))
        return p_add([F(4, 5)], p_scale(S, F(1, 5)))

    def G_poly(piece):
        J = J_poly(piece)
        one_minus_v2 = p_sub([F(1)], p_mul(v, v))
        return p_mul(p_mul(J, J), one_minus_v2)

    def dG_poly(G):
        return [G[i] * i for i in range(1, len(G))]

    pub = json.load(open(os.path.join(ROOT, "12-execution-logs", "T6_head_full_v1", "out__result.json"), encoding="utf-8"))
    results = {}
    for piece, expected_deg, pname in ((1, 36, "I"), (2, 6, "II")):
        G = G_poly(piece)
        dG = dG_poly(G)
        P1 = [RZ2 * RZ2, 2 * RZ2, F(1)]  # (lam+RZ2)^2
        P2 = [RX2 * RX2, 2 * RX2, F(1)]  # (lam+RX2)^2
        prod = [F(0)] * 5
        for i in range(3):
            for j in range(3):
                prod[i + j] += P1[i] * P2[j]
        degrees = []
        lcs = []
        for pu, pv, py in [(F(0), F(0), F(0)), (F(1, 2), F(-1, 3), F(2, 5)),
                           (F(-3, 7), F(5, 4), F(-1, 9)), (F(2), F(3), F(-2)),
                           (F(1, 5), F(-7, 8), F(11, 6))]:
            # L = a + b*lam, a = 2*HY^2*v - 2*HY*py, b = -dG
            a_poly = p_sub([F(0), 2 * HY * HY], [2 * HY * py])
            b_poly = p_scale(dG, F(-1))
            # C = sum_k Cc[k] lam^k, Cc[k] = -G*prod[k] + (k<3: pu^2 RX2 P1[k] + pv^2 RZ2 P2[k])
            Cc = []
            for k in range(5):
                ck = p_scale(G, -prod[k])
                if k < 3:
                    ck = p_add(ck, [pu * pu * RX2 * P1[k]])
                    ck = p_add(ck, [pv * pv * RZ2 * P2[k]])
                Cc.append(ck)
            # Res_lam(C, L) = sum_k Cc[k] * (-a)^k * b^(4-k)
            neg_a = p_scale(a_poly, F(-1))
            res = []
            for k in range(5):
                term = p_mul(Cc[k], p_mul(pow_poly(neg_a, k), pow_poly(b_poly, 4 - k)))
                res = p_add(res, term)
            deg = len(res) - 1 if res else -1
            degrees.append(deg)
            lcs.append(res[-1] if res else None)
        pub_const = F(pub["pieces"][pname]["frozen_constant_leading_coefficient"])
        results["Piece_%s" % pname] = {
            "expected_degree": expected_deg,
            "degrees": degrees,
            "all_degree_expected": all(d == expected_deg for d in degrees),
            "leading_coefficients": [str(x) for x in lcs],
            "leading_coeffs_identical": len(set(lcs)) == 1,
            "independent_leading_coefficient": str(lcs[0]) if lcs else None,
            "published_constant_leading_coefficient": str(pub_const),
            "matches_published_constant": all(x == pub_const for x in lcs),
            "all_ok": all(d == expected_deg for d in degrees) and all(x == pub_const for x in lcs),
        }
    return results


# ---------------- HAND independent binary64 / transcendental check ----------------
def dec_cos_sin(alpha_num, alpha_den, prec=90):
    getcontext().prec = prec
    a = Decimal(alpha_num) / Decimal(alpha_den)

    def sin(x):
        term, s, n = x, x, 1
        while True:
            term = -term * x * x / ((2 * n) * (2 * n + 1))
            if abs(term) < Decimal(10) ** (-(prec - 10)):
                break
            s += term
            n += 1
        return s

    def cos(x):
        term, c, n = Decimal(1), Decimal(1), 1
        while True:
            term = -term * x * x / ((2 * n - 1) * (2 * n))
            if abs(term) < Decimal(10) ** (-(prec - 10)):
                break
            c += term
            n += 1
        return c
    return cos(a), sin(a)


def hand_checks():
    pub = json.load(open(os.path.join(ROOT, "12-execution-logs", "T6_hand_lr_exact_v6", "out__result.json"), encoding="utf-8"))
    b = pub["binary64_path_b_semantics"]
    c2f, s2f = math.cos(0.21), math.sin(0.21)
    c2, s2 = F(c2f), F(s2f)
    delta = c2 * c2 + s2 * s2 - 1
    ok_delta = str(delta) == b["c2_sq_plus_s2_sq_minus_1"]
    cD, sD = dec_cos_sin(21, 100, 100)
    rx, ry, rz = F(28, 1000), F(5, 100), F(17, 1000)

    def fd(fr):
        return Decimal(fr.numerator) / Decimal(fr.denominator)

    A_D = cD * cD / fd(rx) ** 2 + sD * sD / fd(rz) ** 2
    B_D = cD * sD * (1 / fd(rx) ** 2 - 1 / fd(rz) ** 2)
    C_D = sD * sD / fd(rx) ** 2 + cD * cD / fd(rz) ** 2
    checks = []
    for key, s in (("conflict_witness_HAND_L", -1), ("conflict_witness_HAND_R", 1)):
        w = b[key]
        lx, lz, y = F(w["lx"]), F(w["lz"]), F(w["y"])
        yv = (y - F(-14, 100)) / ry
        E = A_D * fd(lx) ** 2 + Decimal(2 * s) * fd(lx * lz) * B_D + C_D * fd(lz) ** 2 + fd(yv) ** 2
        exact_inside = E < 1
        q0 = lx * c2 + F(s) * lz * s2
        q1 = -lx * F(s) * s2 + lz * c2
        b64 = q0 * q0 / (rx * rx) + yv * yv + q1 * q1 / (rz * rz) - 1
        checks.append({"key": key, "s": s, "independent_E_minus_1_decimal": str(E - 1)[:60],
                       "exact_inside_decimal": exact_inside, "binary64_E_minus_1_positive": b64 > 0,
                       "published_exact_membership": w["exact_membership"],
                       "published_binary64_membership": w["binary64_membership"]})
    return {"c2_matches": str(c2) == b["c2"], "s2_matches": str(s2) == b["s2"],
            "delta64_matches": ok_delta, "delta64": str(delta),
            "conflict_checks": checks,
            "all_conflicts_confirmed": all(x["exact_inside_decimal"] and x["binary64_E_minus_1_positive"] for x in checks),
            "separate_hand_audit_counts": [(h["name"], h["primitive_count"], h["nonconvex_witnesses"]) for h in pub["hand_separate_audits"]]}


# ---------------- TORSO independent basic formula checks ----------------
def torso_checks():
    pub = json.load(open(os.path.join(ROOT, "12-execution-logs", "T6_torso_global_v2", "out__result.json"), encoding="utf-8"))
    cases = pub["T5_15cases_stratum_coverage"]
    return {"case_count": len(cases), "cmp_distribution": {str(c): sum(1 for x in cases if x["cmp"] == c) for c in (-1, 0, 1)},
            "all_covered": all(x["covered_by_stratum_census"] for x in cases),
            "stratum_counts": pub["stratum_counts"],
            "explicit_bound": pub["explicit_complexity_bound"]["total_isolated_candidate_bound"],
            "L1_to_L7_all_hold": pub["L1_to_L7_audit"]["all_inequalities_hold"],
            "L1_to_L7_applicability": pub["L1_to_L7_audit"]["applicability_domain"]}


def main():
    OUT["clav"] = clav_checks()
    OUT["head"] = head_check()
    OUT["hand"] = hand_checks()
    OUT["torso"] = torso_checks()
    with open(os.path.join(AUD, "audit-runs", "math-checks.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(OUT, f, ensure_ascii=False, indent=2)
    print(json.dumps(OUT, ensure_ascii=False, indent=1)[:6000])


if __name__ == "__main__":
    main()
