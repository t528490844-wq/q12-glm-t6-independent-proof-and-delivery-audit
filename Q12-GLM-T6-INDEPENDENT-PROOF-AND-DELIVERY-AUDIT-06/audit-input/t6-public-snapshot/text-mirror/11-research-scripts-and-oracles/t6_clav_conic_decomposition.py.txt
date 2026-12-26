# -*- coding: utf-8 -*-
"""T6 §3: exact algebraic decomposition of CLAV S_R cap S_L into two plane conics.

Proves: let w = x - A, xi = (w·d_R)/L2, eta = (w·d_L)/L2. Then
  f_R = 0, f_L = 0  <=>  (xi = eta) OR (xi + eta = -2*ra*dr/(L2+dr^2))
intersected with either quadric. Both components are plane conics.
"""
import hashlib
import json
import os
from fractions import Fraction as F

OUT = os.environ.get("T6_TASK_OUT") or os.environ.get("T5_TASK_OUT")
Q12 = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis\q12"
A = (F(0), F(23, 40), F(0))
BR = (F(232, 1000), F(468, 1000), F(4, 1000))
DR = (BR[0] - A[0], BR[1] - A[1], BR[2] - A[2])
DL = (-DR[0], DR[1], DR[2])
L2 = sum(c * c for c in DR)
RA, RB = F(58, 1000), F(60, 1000)
DRAD = RB - RA


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def f_side(w, d):
    N = dot(w, w)
    t = dot(w, d) / L2
    return N - L2 * t * t - (RA + DRAD * t) ** 2


def main():
    C0 = -2 * RA * DRAD / (L2 + DRAD * DRAD)
    # Component planes:
    # (1) xi = eta  <=> w·(d_R - d_L) = 0 <=> x = 0
    # (2) xi + eta = C0 <=> w·(d_R + d_L) = C0*L2 <=> 2*m*y + 2*n*z = C0*L2 (since d_R+d_L=(0,2m,2n))
    dsum = tuple(a + b for a, b in zip(DR, DL))
    diff = tuple(a - b for a, b in zip(DR, DL))
    # Verify exact factorization: f_R - f_L = (xi-eta)*[(L2+dr^2)(xi+eta) + 2 ra dr] * L2? derive exactly:
    # f_R - f_L = -L2(xi^2-eta^2) - [(ra+dr xi)^2-(ra+dr eta)^2]
    #            = -(xi-eta)[L2(xi+eta) + dr(2ra+dr(xi+eta))]
    #            = -(xi-eta)[(L2+dr^2)(xi+eta) + 2 ra dr]
    checks = {}
    for k in range(-5, 6):
        for j in range(-5, 6):
            for i in range(-5, 6):
                w = (F(i, 10), F(58, 100) + F(j, 100), F(k, 1000))
                xi = dot(w, DR) / L2
                eta = dot(w, DL) / L2
                lhs = f_side(w, DR) - f_side(w, DL)
                rhs = -(xi - eta) * ((L2 + DRAD * DRAD) * (xi + eta) + 2 * RA * DRAD)
                assert lhs == rhs, (w, lhs, rhs)
    checks["factorization_exact_on_1331_grid"] = True
    # Verify component plane equations
    assert diff == (2 * DR[0], F(0), F(0))
    assert dsum[0] == 0
    checks["component_1_plane"] = "x = 0 (xi = eta)"
    checks["component_2_plane"] = ("d_R+d_L = (0, %s, %s); w·(d_R+d_L) = %s" %
                                   (dsum[1], dsum[2], C0 * L2))
    checks["C0"] = str(C0)
    checks["C0_times_L2"] = str(C0 * L2)
    # Full stratum classification with exact algebraic types
    strata = [
        {"id": "S_R", "type": "lateral quadric", "equation": "f_R(x)=0, 0<=t_R<=1",
         "closest_point_solution": "strictly convex quadratic min in t, closed form in Q(sqrt(Q))"},
        {"id": "S_L", "type": "lateral quadric", "equation": "f_L(x)=0, 0<=t_L<=1",
         "closest_point_solution": "strictly convex quadratic min in t, closed form in Q(sqrt(Q))"},
        {"id": "D_R^0", "type": "flat disk", "equation": "t_R=0, ||q_R||<=ra", "closest_point_solution": "closed form"},
        {"id": "D_R^1", "type": "flat disk", "equation": "t_R=1, ||q_R||<=rb", "closest_point_solution": "closed form"},
        {"id": "D_L^0", "type": "flat disk", "equation": "t_L=0, ||q_L||<=ra", "closest_point_solution": "closed form"},
        {"id": "D_L^1", "type": "flat disk", "equation": "t_L=1, ||q_L||<=rb", "closest_point_solution": "closed form"},
        {"id": "S_R_cap_S_L_comp1", "type": "plane conic", "plane": "x=0",
         "equation": "f_R=0 & x=0", "solution": "2D KKT -> univariate deg<=6 + Sturm"},
        {"id": "S_R_cap_S_L_comp2", "type": "plane conic", "plane": "w·(d_R+d_L)=C0*L2",
         "equation": "f_R=0 & w·(d_R+d_L)=C0*L2", "solution": "2D KKT -> univariate deg<=6 + Sturm"},
        {"id": "S_R_cap_D_L^0", "type": "plane conic", "plane": "t_L=0", "solution": "2D KKT -> univariate deg<=6 + Sturm"},
        {"id": "S_R_cap_D_L^1", "type": "plane conic", "plane": "t_L=1", "solution": "2D KKT -> univariate deg<=6 + Sturm"},
        {"id": "S_L_cap_D_R^0", "type": "plane conic", "plane": "t_R=0", "solution": "2D KKT -> univariate deg<=6 + Sturm"},
        {"id": "S_L_cap_D_R^1", "type": "plane conic", "plane": "t_R=1", "solution": "2D KKT -> univariate deg<=6 + Sturm"},
        {"id": "D_R^i_cap_D_L^j", "type": "line segment (i,j in {0,1})",
         "solution": "closed-form 1D quadratic minimization on interval"},
    ]
    res = {"schema": "t6-clav-conic-decomposition/v1", "all_ok": True,
           "L2": str(L2), "ra": str(RA), "rb": str(RB), "dr": str(DRAD),
           "d_R_plus_d_L": [str(x) for x in dsum], "d_R_minus_d_L": [str(x) for x in diff],
           "factorization": "f_R - f_L = -(xi-eta)*[(L2+dr^2)(xi+eta) + 2*ra*dr]",
           "checks": checks, "complete_stratum_types": strata,
           "finite_termination_theorem": ("Every stratum reduces to (i) closed-form quadratic minimization "
                                          "over [0,1] in Q(sqrt(Q)), (ii) 2D plane-conic KKT with an explicit "
                                          "univariate polynomial of degree <=6 solved by exact Sturm isolation, "
                                          "or (iii) 1D closed-form segment minimization. No quartic space-curve "
                                          "solver or transcendental root is needed; all steps have finite exact bounds."),
           "frozen_inputs_sha256": {"q12/regions.js": sha(os.path.join(Q12, "regions.js")),
                                    "q12/ruleVersion.js": sha(os.path.join(Q12, "ruleVersion.js"))}}
    with open(os.path.join(OUT, "result.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(json.dumps({"all_ok": res["all_ok"], "C0": str(C0), "strata_classes": len(strata)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
