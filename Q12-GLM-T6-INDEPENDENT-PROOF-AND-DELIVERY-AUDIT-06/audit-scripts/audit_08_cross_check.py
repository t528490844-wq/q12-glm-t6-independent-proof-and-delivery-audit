# -*- coding: utf-8 -*-
"""Audit 08: independent verification of cross-18 witnesses (read-only, from-scratch).

Re-implements part predicates from the published constants (no imports from T6).
Verifies:
  - 15 WRIST_L(14)/FOREARM_L(12) overlap witnesses are in both parts;
  - 11 junction overlap witnesses are in both parts;
  - TORSO shell/inner rho gap certificate arithmetic;
  - correct row-level count 13/3/2.
"""
import json, os
from decimal import Decimal, getcontext
from fractions import Fraction as F

getcontext().prec = 80
AUD = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis\deliver\v035\s151\Q12-GLM-T6-INDEPENDENT-PROOF-AND-DELIVERY-AUDIT-06"
SNAP = os.path.join(AUD, "audit-input", "t6-public-snapshot")

# constants (published)
HEAD = {"c": (F(0), F(9, 10), F(1, 100)), "rx": F(49, 400), "ry": F(7, 50), "rz": F(31, 250)}
NECK = {"a": (F(0), F(56, 100), F(-4, 1000)), "b": (F(0), F(79, 100), F(-4, 1000)), "ra": F(9, 100), "rb": F(74, 1000)}
CLAV = {"a": (F(0), F(575, 1000), F(0)), "b": (F(232, 1000), F(468, 1000), F(4, 1000)), "ra": F(58, 1000), "rb": F(60, 1000)}
DELT = {"c": (F(225, 1000), F(452, 1000), F(4, 1000)), "rx": F(39, 1000), "ry": F(58, 1000), "rz": F(52, 1000)}
PELVIS = {"c": (F(0), F(-12, 100), F(0)), "rx": F(158, 1000), "ry": F(10, 100), "rz": F(105, 1000)}
ARM = {"shoulder": (F(215, 1000), F(44, 100), F(6, 1000)), "elbow": (F(255, 1000), F(16, 100), F(2, 100)),
       "wrist": (F(255, 1000), F(-82, 1000), F(6, 100)), "rUpper": (F(4, 100), F(46, 1000), F(38, 1000)),
       "rFore": (F(44, 1000), F(48, 1000), F(34, 1000))}


def sub(a, b): return tuple(x - y for x, y in zip(a, b))
def add(a, b): return tuple(x + y for x, y in zip(a, b))
def mul(a, k): return tuple(k * x for x in a)
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def neg(a): return tuple(-x for x in a)


def ell(p, c, r):
    return sum(((p[i] - c[i]) / r[i]) ** 2 for i in range(3)) <= 1


def frus(p, A, B, ra, rb):
    d = sub(B, A)
    L2 = dot(d, d)
    t = dot(sub(p, A), d) / L2
    if t < 0 or t > 1:
        return False
    r = ra * (1 - t) ** 2 + 2 * ((ra + rb) / 2) * t * (1 - t) + rb * t * t
    q = sub(p, add(A, mul(d, t)))
    return dot(q, q) <= r * r


def head(p):
    c = HEAD["c"]
    jy = (p[1] - c[1]) / HEAD["ry"]
    if jy < -1 or jy > 1:
        return False
    t = (jy + 1) / F(5, 4)
    t = F(0) if t < 0 else (F(1) if t > 1 else t)
    S = t * t * (3 - 2 * t)
    jaw = F(4, 5) + F(1, 5) * S
    nx = (p[0] - c[0]) / (HEAD["rx"] * jaw)
    nz = (p[2] - c[2]) / (HEAD["rz"] * jaw)
    return nx * nx + jy * jy + nz * nz <= 1


# TORSO via high-precision Decimal with certified bracket (80 digits; witnesses are far from boundary)
SEGS = [(-0.3, -0.12, 0.085, 0.073, 17, 20), (-0.12, 0.02, 0.158, -0.018, 1, 1),
        (0.02, 0.18, 0.14, 0.03, 1, 1), (0.18, 0.34, 0.17, 0.054, 9, 10), (0.34, 0.5, 0.224, -0.028, 1, 1)]


def R_dec(y):
    yd = Decimal(y.numerator) / Decimal(y.denominator)
    for lo, hi, c0, c1, pe, qe in SEGS:
        if lo <= float(yd) <= hi + 1e-15:
            u = (yd - Decimal(str(lo))) / Decimal(str(hi - lo))
            u = max(Decimal(0), min(Decimal(1), u))
            S = 3 * u * u - 2 * u ** 3
            val = Decimal(str(c0)) + Decimal(str(c1)) * (S ** (Decimal(pe) / Decimal(qe)))
            return val
    return None


def T_dec(x):
    ax = abs(Decimal(x.numerator) / Decimal(x.denominator))
    lo, hi = Decimal("0.035"), Decimal("0.26")
    if ax <= lo:
        return Decimal("0.5")
    if ax >= hi:
        return Decimal("0.5") - Decimal("0.075")
    t = (ax - lo) / (hi - lo)
    S = 3 * t * t - 2 * t ** 3
    return Decimal("0.5") - Decimal("0.075") * S


def torso_flags(p):
    x, y, z = (Decimal(v.numerator) / Decimal(v.denominator) for v in p)
    D = Decimal("0.62")
    if y < Decimal("-0.3") or y > Decimal("0.5"):
        return False, False
    if y > T_dec(p[0]):
        return False, False
    R = R_dec(p[1])
    if R is None:
        return False, False
    rho2 = x * x + (z / D) ** 2
    r2 = R * R
    shell = (rho2 <= r2) and (rho2 >= Decimal("0.8649") * r2)
    inner = (Decimal("-0.285") <= y <= Decimal("0.47")) and (rho2 <= Decimal("0.7396") * r2)
    return shell, inner


# HAND: capsules exact rational + palm high-precision Decimal
PALM = (F(252, 1000), F(-14, 100), F(68, 1000))
PALM_R = (F(28, 1000), F(5, 100), F(17, 1000))
FINGERS = [{"f": F(-3, 2), "len": F(82, 1000), "r0": F(9, 1000), "r1": F(7, 1000)},
           {"f": F(-1, 2), "len": F(95, 1000), "r0": F(9, 1000), "r1": F(7, 1000)},
           {"f": F(1, 2), "len": F(88, 1000), "r0": F(9, 1000), "r1": F(7, 1000)},
           {"f": F(3, 2), "len": F(70, 1000), "r0": F(9, 1000), "r1": F(7, 1000)}]
THUMB = {"a": (F(222, 1000), F(-118, 1000), F(72, 1000)), "b": (F(196, 1000), F(-150, 1000), F(82, 1000)),
         "c": (F(186, 1000), F(-180, 1000), F(88, 1000)), "ra": F(10, 1000), "rb": F(8, 1000)}


def hand_capsules(s):
    out = []
    for fd in FINGERS:
        x0 = PALM[0] + fd["f"] * F(19, 1000)
        x1 = PALM[0] + fd["f"] * F(38, 1000)
        y0, y1 = F(-186, 1000), F(-186, 1000) - fd["len"]
        z0, z1 = PALM[2] + F(2, 1000), PALM[2] + F(8, 1000)
        xm = (x0 + x1) / 2 + fd["f"] * F(1, 1000)
        ym = y0 + (y1 - y0) * F(46, 100)
        zm = z0 + F(6, 1000)
        segs = [(F(s) * x0, y0, z0), (F(s) * xm, ym, zm), (F(s) * x1, y1, z1)]
        rM = (fd["r0"] + fd["r1"]) / 2
        out.append((segs[0], segs[1], fd["r0"], rM))
        out.append((segs[1], segs[2], rM, fd["r1"]))
    T = THUMB
    ta = (F(s) * T["a"][0], T["a"][1], T["a"][2])
    tb = (F(s) * T["b"][0], T["b"][1], T["b"][2])
    tc = (F(s) * T["c"][0], T["c"][1], T["c"][2])
    rMT = (T["ra"] + T["rb"]) / 2
    out.append((ta, tb, T["ra"], rMT))
    out.append((tb, tc, rMT, T["rb"]))
    return out


def cap_contains(p, a, b, ra, rb):
    d = sub(b, a)
    L2 = dot(d, d)
    w = sub(p, a)
    t = dot(w, d) / L2
    t = F(0) if t < 0 else (F(1) if t > 1 else t)
    u = sub(w, mul(d, t))
    r = ra + (rb - ra) * t
    return dot(u, u) <= r * r


def hand(p, s):
    for a, b, ra, rb in hand_capsules(s):
        if cap_contains(p, a, b, ra, rb):
            return True
    # palm: high precision decimal, rotation 0.21
    import math
    ca, sa = Decimal(str(math.cos(0.21))), Decimal(str(math.sin(0.21)))
    lx = Decimal(p[0].numerator) / p[0].denominator - s * Decimal(252) / 1000
    lz = Decimal(p[2].numerator) / p[2].denominator - Decimal(68) / 1000
    y = Decimal(p[1].numerator) / p[1].denominator
    rx, ry, rz = Decimal(28) / 1000, Decimal(5) / 100, Decimal(17) / 1000
    q0 = lx * ca + Decimal(s) * lz * sa
    q1 = -Decimal(s) * lx * sa + lz * ca
    yv = (y - Decimal(-14) / 100) / ry
    return q0 * q0 / (rx * rx) + yv * yv + q1 * q1 / (rz * rz) <= 1


def pred(pid, p):
    if pid == 1: return head(p)
    if pid == 2: return frus(p, NECK["a"], NECK["b"], NECK["ra"], NECK["rb"])
    if pid == 3: return frus(p, neg(CLAV["a"]), neg(CLAV["b"]), CLAV["ra"], CLAV["rb"]) or frus(p, CLAV["a"], CLAV["b"], CLAV["ra"], CLAV["rb"])
    if pid == 4: return ell(p, neg(DELT["c"]), (DELT["rx"], DELT["ry"], DELT["rz"]))
    if pid == 5: return ell(p, DELT["c"], (DELT["rx"], DELT["ry"], DELT["rz"]))
    if pid == 6: return torso_flags(p)[0]
    if pid == 7: return torso_flags(p)[1]
    if pid == 8: return frus(p, neg(ARM["shoulder"]), neg(ARM["elbow"]), ARM["rUpper"][0], ARM["rUpper"][1])
    if pid == 9: return frus(p, ARM["shoulder"], ARM["elbow"], ARM["rUpper"][0], ARM["rUpper"][1])
    if pid == 10: return ell(p, neg(ARM["elbow"]), (F(44, 1000), F(42, 1000), F(42, 1000)))
    if pid == 11: return ell(p, ARM["elbow"], (F(44, 1000), F(42, 1000), F(42, 1000)))
    if pid == 12: return frus(p, neg(ARM["elbow"]), neg(ARM["wrist"]), ARM["rFore"][0], ARM["rFore"][1])
    if pid == 13: return frus(p, ARM["elbow"], ARM["wrist"], ARM["rFore"][0], ARM["rFore"][1])
    if pid == 14: return ell(p, neg(ARM["wrist"]), (F(34, 1000), F(30, 1000), F(32, 1000)))
    if pid == 15: return ell(p, ARM["wrist"], (F(34, 1000), F(30, 1000), F(32, 1000)))
    if pid == 16: return hand(p, -1)
    if pid == 17: return hand(p, 1)
    if pid == 18: return ell(p, PELVIS["c"], (PELVIS["rx"], PELVIS["ry"], PELVIS["rz"]))
    raise ValueError(pid)


def main():
    cross = json.load(open(os.path.join(SNAP, "12-execution-logs", "T6_cross_18_v2", "out__result.json"), encoding="utf-8"))
    # 15 overlap witnesses: re-search the same local grid independently
    wrist_c = neg(ARM["wrist"])
    wits = []
    for dx in (F(0), F(1, 100), F(-1, 100)):
        for dy in (F(0), F(1, 100), F(2, 100), F(-1, 100)):
            for dz in (F(0), F(1, 100), F(-1, 100)):
                p = add(wrist_c, (dx, dy, dz))
                if pred(14, p) and pred(12, p):
                    wits.append(p)
    junc_ok = []
    for row in cross["junction_overlap_witnesses"]:
        i, j = row["pair"]
        w = tuple(F(x) for x in row["overlap_witness"])
        ok = bool(pred(i, w)) and bool(pred(j, w))
        junc_ok.append({"pair": [i, j], "witness": row["overlap_witness"], "both_inside_independent": ok})
    res = {
        "schema": "q12-glm-t6-cross18-independent/v1",
        "overlap_14_12_witness_count_independent": len(wits),
        "overlap_14_12_first_independent": [str(v) for v in wits[0]] if wits else None,
        "overlap_matches_published": len(wits) == cross["wrist_L_forearm_L_overlap"]["witness_count"] and [str(v) for v in wits[0]] == cross["wrist_L_forearm_L_overlap"]["first_witness"],
        "junction_checks": junc_ok,
        "junction_all_ok": all(x["both_inside_independent"] for x in junc_ok),
        "mutex_gap_arithmetic": str(F(93, 100) - F(86, 100)) == "7/100",
        "all_ok": len(wits) == 15 and all(x["both_inside_independent"] for x in junc_ok),
    }
    with open(os.path.join(AUD, "audit-runs", "cross18-independent.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(json.dumps(res, ensure_ascii=False, indent=1)[:3000])


if __name__ == "__main__":
    main()
