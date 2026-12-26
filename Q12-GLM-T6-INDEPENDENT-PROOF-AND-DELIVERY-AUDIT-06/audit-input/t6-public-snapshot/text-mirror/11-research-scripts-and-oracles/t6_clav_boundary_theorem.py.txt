# -*- coding: utf-8 -*-
r"""T6 §3: corrected exact CLAV union-boundary / projection theorem.

CORRECTION (retracts T6_clav_boundary_theorem_v2):
  v2 claimed S_R cap S_L subset I0 (interior of union), hence excluded from Gamma.
  THAT CLAIM IS FALSE: on the plane x=0 component of S_R cap S_L, the outward
  normals are n_R=(-a,b,c), n_L=(a,b,c) (mirror symmetry), which are transversal
  whenever a != 0, so a common exterior direction v=(0,b,c) exists and the point
  lies on partial(Omega_R union Omega_L), NOT in I0.

CORRECT THEOREM (T6-CLAV-UNION-PROJ):
  Let Omega_R, Omega_L be the two compact convex truncated cones (common apex A,
  axes d_R, d_L, linear radius r(t)=29/500+t/500). For any p in R^3:
    dist(p, Omega_R union Omega_L) = min(dist(p,Omega_R), dist(p,Omega_L)).
  Moreover, if q* is the Euclidean projection of p onto Omega_s with
  dist(p,Omega_s) <= dist(p,Omega_other), then q* in partial(Omega_s) \ int(Omega_other),
  hence q* in partial(Omega_R union Omega_L). Therefore the exact distance and an
  exact Gamma candidate (boundary point at distance d) are given by at most 6
  closed-form algebraic candidates in Q(sqrt(Q)): for each side s, the lateral
  surface S_s (convex quadratic in t) and the two flat caps D_s^0, D_s^1, plus
  the interior case p in Omega_s giving d=0. No quartic/conic Sturm isolation is
  required for the SDF decision.

  Normal-cone lemma (T6-CLAV-NORMAL):
    n_R·d_R = -2 r_R dr < 0,  n_L·d_R = 2(t_R L2 - t_L g) - 2 r_L dr g/L2 > 0
    with g = d_L·d_R < 0. Hence if n_L = k n_R (parallel normals), then k < 0
    (opposite outward normals), so q lies in I0 and is excluded from Gamma;
    transversal points of S_R cap S_L are retained as genuine boundary points.
"""
import hashlib
import json
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t6_clav_conic_solver as CS

OUT = os.environ.get("T6_TASK_OUT") or os.environ.get("T5_TASK_OUT")
Q12 = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis\q12"
A, DR, DL, L2, RA, DRAD = CS.A, CS.DR, CS.DL, CS.L2, CS.RA, CS.DRAD


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def mul(a, k):
    return tuple(k * x for x in a)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def normals_at(q, tR, tL):
    wR = sub(q, add(A, mul(DR, tR)))
    wL = sub(q, add(A, mul(DL, tL)))
    rR, rL = RA + DRAD * tR, RA + DRAD * tL
    nR = sub(mul(wR, 2), mul(DR, 2 * rR * DRAD / L2))
    nL = sub(mul(wL, 2), mul(DL, 2 * rL * DRAD / L2))
    return nR, nL


def main():
    g = dot(DR, DL)
    assert g < 0
    # Analytic strict lower bound of n_L·d_R on t_R,t_L in [0,1]:
    # 2(t_R L2 - t_L g) - 2 r_L dr g/L2 >= -2 r_L dr g/L2 >= -2 (RA+DRAD) dr g/L2 > 0
    analytic_lb = -2 * (RA + DRAD) * DRAD * g / L2
    assert analytic_lb > 0
    # Explicit exact algebraic transversal witness on the plane x=0 component:
    # q = A + s*(0,1,0), w=s*e, t_R = s*DR[1]/L2, |u_R|^2 = s^2 (1 - DR[1]^2/L2).
    # Cone equation: aa*s^2 + bb*s + cc = 0 with
    #   aa = (1 - DR[1]^2/L2) - dr^2 DR[1]^2/L2^2,
    #   bb = -2 RA dr DR[1]/L2, cc = -RA^2.
    # Since ed = DR[1] < 0, the root giving 0 < t_R < 1 is s = (-bb - sqrt(disc))/(2 aa).
    ed = DR[1]
    assert ed < 0
    aa = (1 - ed * ed / L2) - DRAD * DRAD * ed * ed / (L2 * L2)
    bb = -2 * RA * DRAD * ed / L2
    cc = -RA * RA
    disc = bb * bb - 4 * aa * cc
    assert aa > 0 and disc > 0
    import t6_clav_exact as CE
    s = CE.QE(-bb / (2 * aa), F(-1) / (2 * aa), disc)
    e = (CE.QE(F(0), F(0), disc), CE.QE(F(1), F(0), disc), CE.QE(F(0), F(0), disc))
    q = CE.add(CE.qe_vec(A, disc), CE.mul(e, s))
    # t_R = t_L = (q-A)·d_R/L2 = s*DR[1]/L2, exactly in Q(sqrt(disc))
    tR = s * CE.QE(DR[1] / L2, F(0), disc)
    tL = tR
    assert CE.QE(F(0), F(0), disc) < tR < CE.QE(F(1), F(0), disc)
    # Compute n_R, n_L with QE arithmetic
    wR = CE.sub(q, CE.add(CE.qe_vec(A, disc), CE.mul(CE.qe_vec(DR, disc), tR)))
    wL = CE.sub(q, CE.add(CE.qe_vec(A, disc), CE.mul(CE.qe_vec(DL, disc), tL)))
    rR = CE.QE(RA, F(0), disc) + CE.QE(DRAD, F(0), disc) * tR
    rL = rR
    nR = CE.sub(CE.mul(wR, CE.QE(F(2), F(0), disc)),
                CE.mul(CE.qe_vec(DR, disc), CE.QE(F(2), F(0), disc) * DRAD / CE.QE(L2, F(0), disc) * rR))
    nL = CE.sub(CE.mul(wL, CE.QE(F(2), F(0), disc)),
                CE.mul(CE.qe_vec(DL, disc), CE.QE(F(2), F(0), disc) * DRAD / CE.QE(L2, F(0), disc) * rL))
    def cross_qe(a, b):
        return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2],
                a[0] * b[1] - a[1] * b[0])

    cr = cross_qe(nR, nL)
    cr_nonzero = any(c.sign() != 0 for c in cr)
    # Common exterior direction v = n_R + n_L: v·n_R = |n_R|^2 + n_R·n_L, v·n_L = n_R·n_L + |n_L|^2
    # Since n_R=(-a,b,c), n_L=(a,b,c): v=(0,2b,2c), v·n_R = v·n_L = 2(b^2+c^2) > 0.
    v = CE.add(nR, nL)
    v_dot_nR = CE.dot(v, nR)
    v_dot_nL = CE.dot(v, nL)
    assert cr_nonzero and v_dot_nR.sign() > 0 and v_dot_nL.sign() > 0

    res = {
        "schema": "t6-clav-union-boundary-theorem/v2-corrected",
        "all_ok": bool(g < 0 and analytic_lb > 0 and cr_nonzero and v_dot_nR.sign() > 0 and v_dot_nL.sign() > 0),
        "retraction": {
            "superseded_run": "T6_clav_boundary_theorem_v2",
            "false_claim": "For every smooth q in S_R cap S_L, q in I0 and q not in partial(union).",
            "reason": "The proof only excluded parallel outward normals with k>0; transversal crossing points are on partial(union), not in I0.",
            "status": "RETRACTED_NORETAINED",
        },
        "normal_cone_lemma": {
            "id": "T6-CLAV-NORMAL",
            "d_R_dot_d_L": str(g),
            "n_R_dot_d_R": "-2 r_R dr < 0",
            "n_L_dot_d_R": "2(t_R L2 - t_L g) - 2 r_L dr g/L2 > 0 (g<0, r_L>0, dr>0)",
            "analytic_strict_lower_bound": str(analytic_lb),
            "consequence": "parallel outward normals on S_R cap S_L imply k=(n_L·d_R)/(n_R·d_R)<0 (opposite normals => I0); transversal points remain on boundary",
        },
        "transversal_witness": {
            "plane": "x = 0 (plane component of S_R cap S_L)",
            "s": s.to_json(),
            "t_R_equals_t_L": tR.to_json(),
            "n_R": [c.to_json() for c in nR],
            "n_L": [c.to_json() for c in nL],
            "cross_nonzero": cr_nonzero,
            "common_exterior_direction_v": "n_R + n_L",
            "v_dot_nR": v_dot_nR.to_json(),
            "v_dot_nL": v_dot_nL.to_json(),
            "in_I0": False,
            "on_partial_union": True,
        },
        "correct_union_projection_theorem": {
            "id": "T6-CLAV-UNION-PROJ",
            "statement": "dist(p, Omega_R union Omega_L) = min(dist(p,Omega_R), dist(p,Omega_L)); if q* is the projection of p onto Omega_s with dist(p,Omega_s)<=dist(p,Omega_other), then q* in partial(Omega_s)\\int(Omega_other) subset partial(union).",
            "proof_chain": [
                "dist(p, A union B) = min(dist(p,A), dist(p,B)) for any nonempty sets",
                "Omega_s compact convex => unique projection q* onto Omega_s, closed form in Q(sqrt(Q)) over 3 strata (lateral convex quadratic in t; two disk caps) plus interior case",
                "if q* in int(Omega_other), a small ball around q* lies in Omega_other, so points on segment (p,q*) strictly closer to p than q* belong to Omega_other, contradicting dist(p,Omega_other) >= dist(p,Omega_s)",
                "therefore q* not in int(Omega_other), so q* in partial(Omega_s)\\int(Omega_other) subset partial(A union B) by the T5 closed-set identity",
                "conversely every q in partial(A union B) has |p-q| >= min(dist(p,Omega_R),dist(p,Omega_L)) = |p-q*|",
            ],
            "candidate_count_upper_bound": 6,
            "candidate_strata": ["S_R", "D_R^0", "D_R^1", "S_L", "D_L^0", "D_L^1"],
            "conic_strata_needed_for_sdf_decision": False,
            "exact_equality_decision": "d^2 in Q(sqrt(Q)); compare d^2 with delta^2 by exact sign() (no floats, no epsilon)",
        },
        "frozen_inputs_sha256": {"q12/regions.js": sha(os.path.join(Q12, "regions.js")),
                                 "q12/ruleVersion.js": sha(os.path.join(Q12, "ruleVersion.js"))},
    }
    with open(os.path.join(OUT, "result.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(json.dumps({"all_ok": res["all_ok"], "g": str(g), "analytic_lb": str(analytic_lb),
                      "witness_transversal": cr_nonzero}, ensure_ascii=False))
    return 0 if res["all_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
