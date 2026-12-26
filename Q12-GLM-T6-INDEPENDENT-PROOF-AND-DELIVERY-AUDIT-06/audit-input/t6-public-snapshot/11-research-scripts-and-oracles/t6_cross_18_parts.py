# -*- coding: utf-8 -*-
"""T6 §5: 18-part cross-exactness audit with exact rational / certified-interval predicates.

Predicates transcribed from frozen q12/regions.js + q12/ruleVersion.js:
  parts 2,3,8,9,12,13 : frustumFlatContains (exact rational)
  parts 4,5,10,11,14,15,18 : ellipsoidContains (exact rational)
  part 1 HEAD : headContains with smoothstep (exact rational for rational y)
  parts 6,7 TORSO_SHELL / TORSO_INNER : certified IV for R(y) non-integer powers
  parts 16,17 HAND_L/R : certified IV for transcendental palm + exact rational capsules

Audits:
  - 18-part exactness status matrix (research status only; L4/L5 not upgraded)
  - WRIST_L(14) / FOREARM_L(12) historical overlap: exact rational witness
  - TORSO_SHELL(6) / TORSO_INNER(7) MUTEX_MASK disjointness: exact rho gap certificate
  - pairwise junction overlap witness search (certified, no floats)
"""
import hashlib
import json
import math
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t6_hand_lr_exact as H
import t6_torso_global as TG

OUT = os.environ.get("T6_TASK_OUT") or os.environ.get("T5_TASK_OUT")
Q12 = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis\q12"

HEAD = {"c": (F(0), F(9, 10), F(1, 100)), "rx": F(49, 400), "ry": F(7, 50), "rz": F(31, 250)}
NECK = {"a": (F(0), F(56, 100), F(-4, 1000)), "b": (F(0), F(79, 100), F(-4, 1000)),
        "ra": F(9, 100), "rb": F(74, 1000)}
CLAV = {"a": (F(0), F(575, 1000), F(0)), "b": (F(232, 1000), F(468, 1000), F(4, 1000)),
        "ra": F(58, 1000), "rb": F(60, 1000)}
DELT = {"c": (F(225, 1000), F(452, 1000), F(4, 1000)),
        "rx": F(39, 1000), "ry": F(58, 1000), "rz": F(52, 1000)}
PELVIS = {"c": (F(0), F(-12, 100), F(0)), "rx": F(158, 1000), "ry": F(10, 100), "rz": F(105, 1000)}
ARM = {
    "shoulder": (F(215, 1000), F(44, 100), F(6, 1000)),
    "elbow": (F(255, 1000), F(16, 100), F(2, 100)),
    "wrist": (F(255, 1000), F(-82, 1000), F(6, 100)),
    "rUpper": (F(4, 100), F(46, 1000), F(38, 1000)),
    "rFore": (F(44, 1000), F(48, 1000), F(34, 1000)),
}


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def mul(a, k):
    return tuple(k * x for x in a)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def neg(a):
    return tuple(-x for x in a)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def ellipsoid(p, c, r):
    return sum(((p[i] - c[i]) / r[i]) ** 2 for i in range(3)) <= 1


def frustum_flat(p, A, B, rA, rMid, rB):
    d = sub(B, A)
    L2 = dot(d, d)
    t = dot(sub(p, A), d) / L2
    if t < 0 or t > 1:
        return False
    r = rA * (1 - t) ** 2 + 2 * rMid * t * (1 - t) + rB * t * t
    return dot(sub(p, add(A, mul(d, t))), sub(p, add(A, mul(d, t)))) <= r * r


def smoothstep(e0, e1, x):
    t = (x - e0) / (e1 - e0)
    if t < 0:
        t = F(0)
    elif t > 1:
        t = F(1)
    return t * t * (3 - 2 * t)


def head_contains(p):
    jy = (p[1] - HEAD["c"][1]) / HEAD["ry"]
    if jy < -1 or jy > 1:
        return False
    jaw = F(4, 5) + F(1, 5) * smoothstep(-1, F(1, 4), jy)
    nx = (p[0] - HEAD["c"][0]) / (HEAD["rx"] * jaw)
    nz = (p[2] - HEAD["c"][2]) / (HEAD["rz"] * jaw)
    return nx * nx + jy * jy + nz * nz <= 1


def _iroot_floor(n, q):
    """Exact floor of integer q-th root (q >= 1)."""
    if n < 2:
        return n
    lo, hi = 1, 1 << ((n.bit_length() + q - 1) // q + 1)
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if mid ** q <= n:
            lo = mid
        else:
            hi = mid
    return lo


def _pow_rat_bounds(su, p, q, M=10 ** 24):
    """Certified rational [lo,hi] containing su^(p/q) for su in [0,1]."""
    n, d = su.numerator, su.denominator
    k = _iroot_floor(n * (M ** q) // d, q)
    lo, hi = F(k, M), F(k + 1, M)
    return (lo ** p, hi ** p) if p > 1 else (lo, hi)


def torso_r_iv(y):
    """Certified IV for R(y), y rational in [-3/10,1/2]."""
    idx = None
    for i, (lo, hi, *_rest) in enumerate(TG.SEGS):
        if lo <= y <= hi:
            idx = i
            break
    if idx is None:
        return None
    lo, hi, c0, c1, p_exp, q_exp = TG.SEGS[idx]
    u = (y - lo) / (hi - lo)
    su = TG.S(u)
    if p_exp == q_exp == 1:
        return H.IV(c0 + c1 * su)
    a, b = _pow_rat_bounds(su, p_exp, q_exp)
    if c1 >= 0:
        return H.IV(c0 + c1 * a, c0 + c1 * b)
    return H.IV(c0 + c1 * b, c0 + c1 * a)


def torso_flags(p):
    """Return (shell_certified, inner_certified) as True/False/None (None = undecided)."""
    y = p[1]
    if y < F(-3, 10) or y > F(1, 2):
        return False, False
    rho2 = p[0] * p[0] + (p[2] / TG.D) ** 2
    # shell: rho<=1, y<=T(x), rho>=93/100 ; inner: y in [-285/1000,47/100], y<=T(x), rho<=86/100
    if y > TG.T_exact(p[0]):
        return False, False
    r_iv = torso_r_iv(y)
    if r_iv is None:
        return False, False
    # rho = sqrt(rho2)/R(y); compare rho^2 with threshold^2 * R(y)^2
    r2 = r_iv * r_iv
    # shell upper: rho2 <= r2
    cmp_up = (r2 - H.IV(rho2)).sign_certified()
    # shell lower: rho2 >= (93/100)^2 r2
    cmp_lo = (H.IV(rho2) - r2 * H.IV(F(93, 100) ** 2)).sign_certified()
    if F(-285, 1000) <= y <= F(47, 100):
        cmp_in = (r2 * H.IV(F(86, 100) ** 2) - H.IV(rho2)).sign_certified()
        inner = True if cmp_in is not None and cmp_in >= 0 else (False if cmp_in is not None and cmp_in < 0 else None)
    else:
        inner = False
    shell = None
    if cmp_up is not None and cmp_up < 0:
        shell = False
    elif cmp_up is not None and cmp_up >= 0 and cmp_lo is not None and cmp_lo >= 0:
        shell = True
    elif cmp_lo is not None and cmp_lo < 0:
        shell = False
    return shell, inner


def hand_contains(p, s):
    """Certified HAND membership: True / False / None (uncertain transcendental palm)."""
    prims = H.capsule_primitives(s)
    for pr in prims:
        if pr["kind"] == "capsule":
            if H.capsule_contains(p, pr["a"], pr["b"], pr["ra"], pr["rb"]):
                return True
    # palm ellipsoid: q = (lx*c + s*lz*sig, -s*lx*sig + lz*c)
    lx, lz = p[0] - F(s) * H.PALM[0], p[2] - H.PALM[2]
    e = H.palm_form_iv(s, lx, lz, p[1])
    sg = e.sign_certified()
    if sg is not None:
        return sg <= 0
    return None


def frustum3(p, A, B, radii):
    """Exact frustumFlatContains with rMid=(rA+rB)/2, matching regions.js case 2/8/9/12/13."""
    return frustum_flat(p, A, B, radii[0], (radii[0] + radii[1]) / 2, radii[1])


def predicate(part_id, p):
    """Exact/certified membership for part_id 1..18; returns True/False/None."""
    if part_id == 1:
        return head_contains(p)
    if part_id == 2:
        return frustum_flat(p, NECK["a"], NECK["b"], NECK["ra"], (NECK["ra"] + NECK["rb"]) / 2, NECK["rb"])
    if part_id == 3:
        rM = (CLAV["ra"] + CLAV["rb"]) / 2
        return (frustum_flat(p, neg(CLAV["a"]), neg(CLAV["b"]), CLAV["ra"], rM, CLAV["rb"])
                or frustum_flat(p, CLAV["a"], CLAV["b"], CLAV["ra"], rM, CLAV["rb"]))
    if part_id == 4:
        return ellipsoid(p, neg(DELT["c"]), (DELT["rx"], DELT["ry"], DELT["rz"]))
    if part_id == 5:
        return ellipsoid(p, DELT["c"], (DELT["rx"], DELT["ry"], DELT["rz"]))
    if part_id in (6, 7):
        sh, inn = torso_flags(p)
        return sh if part_id == 6 else inn
    if part_id == 8:
        return frustum3(p, neg(ARM["shoulder"]), neg(ARM["elbow"]), ARM["rUpper"])
    if part_id == 9:
        return frustum3(p, ARM["shoulder"], ARM["elbow"], ARM["rUpper"])
    if part_id == 10:
        return ellipsoid(p, neg(ARM["elbow"]), (F(44, 1000), F(42, 1000), F(42, 1000)))
    if part_id == 11:
        return ellipsoid(p, ARM["elbow"], (F(44, 1000), F(42, 1000), F(42, 1000)))
    if part_id == 12:
        return frustum3(p, neg(ARM["elbow"]), neg(ARM["wrist"]), ARM["rFore"])
    if part_id == 13:
        return frustum3(p, ARM["elbow"], ARM["wrist"], ARM["rFore"])
    if part_id == 14:
        return ellipsoid(p, neg(ARM["wrist"]), (F(34, 1000), F(30, 1000), F(32, 1000)))
    if part_id == 15:
        return ellipsoid(p, ARM["wrist"], (F(34, 1000), F(30, 1000), F(32, 1000)))
    if part_id == 16:
        return hand_contains(p, -1)
    if part_id == 17:
        return hand_contains(p, 1)
    if part_id == 18:
        return ellipsoid(p, PELVIS["c"], (PELVIS["rx"], PELVIS["ry"], PELVIS["rz"]))
    raise ValueError(part_id)


def main():
    # 1. WRIST_L(14) / FOREARM_L(12) exact rational overlap witness
    wrist_c = neg(ARM["wrist"])
    overlap_14_12 = []
    for dx in (F(0), F(1, 100), F(-1, 100)):
        for dy in (F(0), F(1, 100), F(2, 100), F(-1, 100)):
            for dz in (F(0), F(1, 100), F(-1, 100)):
                p = add(wrist_c, (dx, dy, dz))
                if predicate(14, p) is True and predicate(12, p) is True:
                    overlap_14_12.append([str(v) for v in p])
    assert overlap_14_12, "WRIST_L/FOREARM_L overlap witness not found"

    # 2. TORSO_SHELL(6) / TORSO_INNER(7) exact disjointness certificate
    # rho_shell >= 93/100 * R(y), rho_inner <= 86/100 * R(y), R(y)>0 => gap >= 7/100*R(y)>0
    shell_inner_gap = {
        "shell_rho_lower": "93/100 * R(y)", "inner_rho_upper": "86/100 * R(y)",
        "gap": "7/100 * R(y) > 0 since R(y)>0 on [-3/10,1/2]",
        "MUTEX_MASK": "0x00000060 = bits 5,6 = part_id 6,7",
        "disjoint_proven": True,
    }

    # 3. Junction pairwise overlap witnesses (certified exact/certified-IV points)
    junctions = {
        (1, 2): (F(0), F(79, 100), F(0)),
        (2, 3): (F(0), F(575, 1000), F(0)),
        (3, 5): CLAV["b"],
        (5, 9): ARM["shoulder"],
        (9, 11): ARM["elbow"],
        (11, 13): ARM["elbow"],
        (13, 15): ARM["wrist"],
        (14, 12): wrist_c,
        (15, 17): (F(255, 1000), F(-112, 1000), F(6, 100)),
        (6, 18): (F(0), F(-15, 100), F(92, 1000)),
        (7, 18): (F(0), F(-21, 100), F(0)),
    }
    pair_rows = []
    for (i, j), p0 in junctions.items():
        # local exact rational search around junction
        found = None
        for sx in range(-4, 5):
            for sy in range(-4, 5):
                for sz in range(-2, 3):
                    p = add(p0, (F(sx, 1000), F(sy, 1000), F(sz, 1000)))
                    vi, vj = predicate(i, p), predicate(j, p)
                    if vi is True and vj is True:
                        found = [str(v) for v in p]
                        break
                if found:
                    break
            if found:
                break
        pair_rows.append({"pair": [i, j], "junction": [str(v) for v in p0],
                          "overlap_witness": found, "overlap_certified": found is not None})

    # 4. 18-part exactness status matrix (research status only)
    statuses = {
        1: ("PROVEN", "T6_head_full_v1 + T5_head_sturm_v1; UG-HEAD-01-REMAIN symbolic Sturm conditions NOT-PROVEN"),
        2: ("PROVEN", "exact rational frustumFlat; convex closed form"),
        3: ("PROVEN", "T6_clav_gamma_complete_v11 + T6_clav_boundary_theorem_v6; 6 closed-form candidates in Q(sqrt(Q))"),
        4: ("PROVEN", "exact rational ellipsoid"),
        5: ("PROVEN", "exact rational ellipsoid"),
        6: ("PARTIAL", "T6_torso_global_v2: semialgebraic stratification + bound 11174400; executable global exact algorithm NOT-PROVEN"),
        7: ("PARTIAL", "same as part 6"),
        8: ("PROVEN", "exact rational frustumFlat"),
        9: ("PROVEN", "exact rational frustumFlat"),
        10: ("PROVEN", "exact rational ellipsoid"),
        11: ("PROVEN", "exact rational ellipsoid"),
        12: ("PROVEN", "exact rational frustumFlat"),
        13: ("PROVEN", "exact rational frustumFlat"),
        14: ("PROVEN", "exact rational ellipsoid"),
        15: ("PROVEN", "exact rational ellipsoid"),
        16: ("CONDITIONAL", "T6_hand_lr_exact_v6: palm algebraic over Q(c); path B binary64 semantic conflict proven; global exact union SDF NOT-PROVEN"),
        17: ("CONDITIONAL", "T6_hand_lr_exact_v6: separate HAND_R audit; same conditional status"),
        18: ("PROVEN", "exact rational ellipsoid"),
    }
    matrix = []
    for pid in range(1, 19):
        st, ev = statuses[pid]
        matrix.append({"part_id": pid, "exact_sdf_research_status": st, "evidence": ev,
                       "L4_formal_test_status": "NOT-RUN", "L5_production_certificate_status": "NOT-RUN"})

    res = {
        "schema": "t6-cross-18-part-exactness/v1",
        "all_ok": bool(overlap_14_12 and shell_inner_gap["disjoint_proven"] and
                       all(r["overlap_certified"] for r in pair_rows)),
        "predicate_source": "q12/regions.js regionContains 1..18 + q12/ruleVersion.js SOURCE_FORM_CONSTANTS",
        "wrist_L_forearm_L_overlap": {
            "pair": [14, 12], "witness_count": len(overlap_14_12),
            "first_witness": overlap_14_12[0],
            "status": "EXACT_RATIONAL_OVERLAP_CONFIRMED (allowed by MUTEX_MASK=0x60; not a defect unless policy forbids)",
        },
        "shell_inner_mutex_certificate": shell_inner_gap,
        "junction_overlap_witnesses": pair_rows,
        "part_status_matrix": matrix,
        "status_counts": {k: sum(1 for r in matrix if r["exact_sdf_research_status"] == k)
                          for k in ("PROVEN", "PARTIAL", "CONDITIONAL", "NOT-PROVEN", "NOT-RUN", "UNVERIFIED", "BLOCKED")},
        "L4_L5_upgrade": False,
        "frozen_inputs_sha256": {"q12/regions.js": sha(os.path.join(Q12, "regions.js")),
                                 "q12/ruleVersion.js": sha(os.path.join(Q12, "ruleVersion.js"))},
    }
    with open(os.path.join(OUT, "result.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(json.dumps({"all_ok": res["all_ok"], "witnesses_14_12": len(overlap_14_12),
                      "junctions": len(pair_rows), "status_counts": res["status_counts"]}, ensure_ascii=False))
    return 0 if res["all_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
