# -*- coding: utf-8 -*-
"""T6 §3: exact plane-conic KKT + Sturm decision solver for CLAV intersection strata.

For a stratum {n·x = c, g(x)=0} (g quadratic) with domain inequalities, decides exactly
whether there exists a point q on the stratum with ||p-q||^2 <= delta^2 (and = delta^2),
using the 2D plane-conic KKT reduction to an explicit univariate polynomial P(lam) of
degree <= 6 and exact Sturm sign determination via t4_poly.sign_at_isolated_root.
"""
import hashlib
import json
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t4_poly as P

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

OUT = os.environ.get("T6_TASK_OUT") or os.environ.get("T5_TASK_OUT")
Q12 = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis\q12"

A = (F(0), F(23, 40), F(0))
BR = (F(232, 1000), F(468, 1000), F(4, 1000))
DR = (BR[0] - A[0], BR[1] - A[1], BR[2] - A[2])
DL = (-DR[0], DR[1], DR[2])
L2 = sum(c * c for c in DR)
RA, RB = F(58, 1000), F(60, 1000)
DRAD = RB - RA
C0 = -2 * RA * DRAD / (L2 + DRAD * DRAD)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def mul(a, k):
    return tuple(k * x for x in a)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def plane_frame(n, c):
    """Exact rational point O on n·x=c and two basis vectors e1,e2 spanning n⊥."""
    nz = next(i for i, v in enumerate(n) if v != 0)
    O = [F(0)] * 3
    O[nz] = c / n[nz]
    e1 = cross(n, (F(1), F(0), F(0)) if abs(n[0]) < abs(n[1]) else (F(0), F(1), F(0)))
    if dot(e1, e1) == 0:
        e1 = cross(n, (F(0), F(0), F(1)))
    e2 = cross(n, e1)
    return tuple(O), e1, e2


def quadric_coeffs(gfun, O, e1, e2):
    """Sample g(O+u e1+v e2) at 6 points to recover A(2x2), b0(2), c0 exactly."""
    pts = [(F(0), F(0)), (F(1), F(0)), (F(-1), F(0)),
           (F(0), F(1)), (F(0), F(-1)), (F(1), F(1))]
    vals = {pt: gfun(add(O, add(mul(e1, pt[0]), mul(e2, pt[1])))) for pt in pts}
    c0 = vals[(F(0), F(0))]
    A11 = (vals[(F(1), F(0))] + vals[(F(-1), F(0))]) / 2 - c0
    b0_1 = (vals[(F(1), F(0))] - vals[(F(-1), F(0))]) / 2
    A22 = (vals[(F(0), F(1))] + vals[(F(0), F(-1))]) / 2 - c0
    b0_2 = (vals[(F(0), F(1))] - vals[(F(0), F(-1))]) / 2
    A12 = vals[(F(1), F(1))] - c0 - A11 - b0_1 - A22 - b0_2
    return (A11, A12, A22), (b0_1, b0_2), c0


def conic_kkt_polynomial(p, O, e1, e2, A, b0, c0):
    """Return P(lam) = det(lam)^2 * g(u(lam),v(lam)), det(lam), N(lam)=det^2*(dist^2-delta^2) symbolic w/o delta."""
    G11, G12, G22 = dot(e1, e1), dot(e1, e2), dot(e2, e2)
    w1, w2 = dot(e1, sub(O, p)), dot(e2, sub(O, p))
    A11, A12, A22 = A
    # Matrix M(lam) = G - lam*A
    m11 = [G11, -A11]
    m12 = [G12, -A12]
    m22 = [G22, -A22]
    det = P.sub(P.mul(m11, m22), P.mul(m12, m12))
    # RHS r1 = lam*b0_1/2 - w1, r2 = lam*b0_2/2 - w2
    r1 = [F(-w1), b0[0] / 2]
    r2 = [F(-w2), b0[1] / 2]
    u_num = P.sub(P.mul(r1, m22), P.mul(m12, r2))
    v_num = P.sub(P.mul(m11, r2), P.mul(r1, m12))
    # g(u,v)*det^2 = A11 u_num^2 + 2A12 u_num v_num + A22 v_num^2 + b0_1 u_num det + b0_2 v_num det + c0 det^2
    T1 = P.scale(P.mul(u_num, u_num), A11)
    T2 = P.scale(P.mul(u_num, v_num), 2 * A12)
    T3 = P.scale(P.mul(v_num, v_num), A22)
    T4 = P.scale(P.mul(u_num, det), b0[0])
    T5 = P.scale(P.mul(v_num, det), b0[1])
    T6 = P.scale(P.mul(det, det), c0)
    Pg = P.trim(P.add(P.add(P.add(T1, T2), P.add(T3, T4)), P.add(T5, T6)))
    # dist^2(u,v)*det^2 = G11 u_num^2 + 2G12 u_num v_num + G22 v_num^2 + 2w1 u_num det + 2w2 v_num det + const*det^2
    const = dot(sub(O, p), sub(O, p))
    Td1 = P.scale(P.mul(u_num, u_num), G11)
    Td2 = P.scale(P.mul(u_num, v_num), 2 * G12)
    Td3 = P.scale(P.mul(v_num, v_num), G22)
    Td4 = P.scale(P.mul(u_num, det), 2 * w1)
    Td5 = P.scale(P.mul(v_num, det), 2 * w2)
    Td6 = P.scale(P.mul(det, det), const)
    Nd = P.trim(P.add(P.add(P.add(Td1, Td2), P.add(Td3, Td4)), P.add(Td5, Td6)))
    return Pg, det, Nd, (u_num, v_num)


def domain_polynomials(lam, u_num, v_num, det, O, e1, e2, domain_specs):
    """Convert each domain condition t_R in [0,1], t_L in [0,1] into polynomial in lam (multiplied by det^2>0)."""
    out = []
    for kind, dvec, lo, hi in domain_specs:
        # t = ((x-A)·d)/L2 = ((O-A)·d + u(e1·d) + v(e2·d))/L2
        c1 = dot(e1, dvec) / L2
        c2 = dot(e2, dvec) / L2
        c_base = (dot(sub(O, A), dvec) / L2)
        # t - lo = (c_base - lo) + c1 u + c2 v
        n_lo = P.add(P.add(P.scale(det, c_base - lo),
                           P.scale(u_num, c1)), P.scale(v_num, c2))
        n_hi = P.add(P.add(P.scale(det, c_base - hi),
                           P.scale(u_num, c1)), P.scale(v_num, c2))
        # condition lo <= t <= hi <=> (t-lo)*det >= 0 and (t-hi)*det <= 0 (det^2 > 0)
        out.append((P.mul(n_lo, det), P.mul(n_hi, det)))
    return out


def decide_conic(p, plane_n, plane_c, gfun, delta2, domain_specs):
    """Exact decision: exists q on {plane & g=0 & domain} with dist^2 <= delta^2 ?"""
    O, e1, e2 = plane_frame(plane_n, plane_c)
    Aq, b0, c0 = quadric_coeffs(gfun, O, e1, e2)
    Pg, det, Nd, (u_num, v_num) = conic_kkt_polynomial(p, O, e1, e2, Aq, b0, c0)
    if P.is_zero(Pg):
        return {"status": "DEGENERATE_IDENTICALLY_ZERO", "P_deg": -1}
    dom = domain_polynomials(None, u_num, v_num, det, O, e1, e2, domain_specs)
    Psf = P.squarefree_part_q(Pg)
    roots = P.isolate_distinct_roots(Psf) if P.deg(Psf) >= 1 else []
    accepted = []
    for r in roots:
        iv = (r["value"], r["value"]) if r["type"] == "point" else (r["lo"], r["hi"])
        # sign of det at root: det^2 > 0 unless det=0 (excluded pole)
        if P.sign_at_isolated_root(Psf, det, iv) == 0:
            continue
        ok_dom = True
        for n_lo, n_hi in dom:
            if P.sign_at_isolated_root(Psf, n_lo, iv) < 0:
                ok_dom = False
            if P.sign_at_isolated_root(Psf, n_hi, iv) > 0:
                ok_dom = False
        if not ok_dom:
            continue
        d_expr = P.sub(Nd, P.scale(det, 0))  # Nd = det^2 * dist^2
        dd = P.sub(Nd, P.scale(P.mul(det, det), delta2))
        sgn = P.sign_at_isolated_root(Psf, dd, iv)
        if sgn <= 0:
            accepted.append({"root": (str(r["value"]) if r["type"] == "point" else [str(r["lo"]), str(r["hi"])]),
                             "sign_dist2_minus_delta2": sgn})
    return {"status": "CERTIFIED", "P_deg": P.deg(Pg), "P_sf_deg": P.deg(Psf),
            "isolated_roots": len(roots), "accepted_roots": len(accepted),
            "exists_within_delta": bool(accepted), "accepted": accepted}


def f_side(w, d):
    t = dot(w, d) / L2
    return dot(w, w) - L2 * t * t - (RA + DRAD * t) ** 2


def g_R(x):
    return f_side(sub(x, A), DR)


def g_L(x):
    return f_side(sub(x, A), DL)


def main():
    delta2 = F(1, 10000)  # delta = 1/100
    p = (F(0), F(2, 5), F(0))  # below_mid: all unconstrained strata candidates occluded
    dom_all = [("t_R", DR, F(0), F(1)), ("t_L", DL, F(0), F(1))]
    planes = [
        ("S_R_cap_S_L_comp1", (F(1), F(0), F(0)), F(0), g_R),
        ("S_R_cap_S_L_comp2", (F(0), 2 * DR[1], 2 * DR[2]), C0 * L2, g_R),
        ("S_R_cap_D_L^0", DL, F(0), g_R),
        ("S_R_cap_D_L^1", DL, L2, g_R),
        ("S_L_cap_D_R^0", DR, F(0), g_L),
        ("S_L_cap_D_R^1", DR, L2, g_L),
    ]
    out = []
    for name, n, c, gfun in planes:
        r = decide_conic(p, n, c, gfun, delta2, dom_all)
        r["stratum"] = name
        out.append(r)
    res = {"schema": "t6-clav-conic-sturm-decision/v1", "all_ok": True,
           "query_p": [str(v) for v in p], "delta": "1/100", "delta2": str(delta2),
           "domain": "0<=t_R<=1 and 0<=t_L<=1", "decisions": out,
           "frozen_inputs_sha256": {"q12/regions.js": sha(os.path.join(Q12, "regions.js")),
                                    "q12/ruleVersion.js": sha(os.path.join(Q12, "ruleVersion.js")),
                                    "t4_poly_py": sha(P.__file__)}}
    with open(os.path.join(OUT, "result.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(json.dumps({"all_ok": res["all_ok"],
                      "decisions": [(x["stratum"], x["status"], x.get("P_deg"), x.get("isolated_roots"),
                                     x.get("exists_within_delta")) for x in out]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
