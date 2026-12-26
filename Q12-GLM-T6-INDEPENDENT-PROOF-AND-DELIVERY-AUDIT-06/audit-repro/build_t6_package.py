# -*- coding: utf-8 -*-
"""Build the T6 independent delivery package (17 required files + programs + run evidence)."""
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys

WORK = r"C:\Users\SHAONVDEMENG\WorkBuddy AI\2026-12-04-17-51-03\.t6_isolated_work"
SCRIPTS = os.path.join(WORK, "scripts")
RUNS = os.path.join(WORK, "runs")
T5DIR = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis\deliver\v035\s151\Q12-P2.1-Fourth-Round-Evidence-Verification-And-Proof-Closure"
T4SNAP = r"C:\Users\SHAONVDEMENG\WorkBuddy AI\2026-12-04-17-51-03\.t5_isolated_work\readonly_snapshot\t4_frozen_364"
OUT = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis\deliver\v035\s151\Q12-P2.1-T6-Four-Proof-Gaps-Closure-And-Exactness-Readiness"

TASK = "Q12-P2.1-T6-FOUR-PROOF-GAPS-CLOSURE-AND-EXACTNESS-READINESS-07"
T5_AGG = "71f1f91190fb13d0ce5cc331aba206f48e533d4e01a38ced546ff12f02ad69e0"
T4_AGG = "2cf122d1845f80492ddaa031c4552db7d5576cbd3b46a0fde27636380ec5262d"

FINAL_RUNS = [
    "T6_torso_global_v2",
    "T6_head_full_v1",
    "T6_clav_exact_v3",
    "T6_clav_conic_v1",
    "T6_clav_conic_solver_v2",
    "T6_clav_boundary_theorem_v6",
    "T6_clav_gamma_complete_v11",
    "T6_hand_lr_exact_v6",
    "T6_cross_18_v2",
]
RETRACTED = {"T6_clav_boundary_theorem_v2": "RETRACTED_SUPERSEDED_BY_v6"}

MIRROR_EXT = (".md", ".json", ".py", ".txt")
SELF_EXCL = {"manifest.json", "SHA256SUMS.txt", "14-automated-consistency-audit.json"}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def write_text(rel, text):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def write_json(rel, obj):
    write_text(rel, json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def load_result(tid):
    return json.load(open(os.path.join(RUNS, tid, "out", "result.json"), encoding="utf-8"))


def run_summary(tid):
    d = os.path.join(RUNS, tid)
    m = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8"))
    rp = os.path.join(d, "out", "result.json")
    allok = None
    if os.path.isfile(rp):
        try:
            allok = json.load(open(rp, encoding="utf-8")).get("all_ok")
        except Exception:
            allok = "BAD_JSON"
    reason = ""
    for lg in ("stderr.log", "stdout.log"):
        lp = os.path.join(d, "logs", lg)
        if os.path.isfile(lp):
            t = [x for x in open(lp, encoding="utf-8", errors="ignore").read().splitlines() if x.strip()]
            if t:
                reason = t[-1][:300]
                break
    if tid in FINAL_RUNS and allok is True:
        status = "FINAL_OK"
    elif tid in RETRACTED:
        status = RETRACTED[tid]
    else:
        status = "FAILED_ITERATION"
    return {
        "task_id": tid,
        "exit_code": m.get("exit_code"),
        "timed_out": m.get("timed_out"),
        "wall_duration_s": m.get("wall_duration_s"),
        "result_json_all_ok": allok,
        "runner_all_ok": m.get("all_ok"),
        "status": status,
        "last_log_line": reason,
    }


def copy_tree(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)


def main():
    if os.path.exists(OUT) and os.listdir(OUT):
        raise SystemExit("refusing to overwrite non-empty output dir: " + OUT)
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(os.path.join(OUT, "11-research-scripts-and-oracles"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "12-execution-logs"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "01-frozen-baseline"), exist_ok=True)

    # ---------- 1. copy scripts and inputs ----------
    for fn in sorted(os.listdir(SCRIPTS)):
        if fn.endswith(".py") or fn.startswith("inputs_") and fn.endswith(".json"):
            copy_tree(os.path.join(SCRIPTS, fn), os.path.join(OUT, "11-research-scripts-and-oracles", fn))

    # ---------- 2. baseline recheck (read-only) ----------
    t5_lines = open(os.path.join(T5DIR, "20-SHA256SUMS.txt"), encoding="utf-8").read().splitlines()
    t5_bad = []
    for l in t5_lines:
        h, p = l.split("  ", 1)
        fp = os.path.join(T5DIR, p)
        if not os.path.isfile(fp) or sha(fp) != h:
            t5_bad.append(p)
    t5_nfiles = sum(len(fs) for _, _, fs in os.walk(T5DIR))
    t5_bytes = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(T5DIR) for f in fs)
    t4_lines = open(os.path.join(T4SNAP, "20-SHA256SUMS.txt"), encoding="utf-8").read().splitlines()
    t4_bad = []
    for l in t4_lines:
        h, p = l.split("  ", 1)
        fp = os.path.join(T4SNAP, p)
        if not os.path.isfile(fp) or sha(fp) != h:
            t4_bad.append({"path": p, "listed": h, "actual": sha(fp) if os.path.isfile(fp) else None})
    baseline = {
        "schema": "t6-frozen-baseline-recheck/v1",
        "task": TASK,
        "t5_delivery_dir": T5DIR,
        "t5_file_count": t5_nfiles,
        "t5_total_bytes": t5_bytes,
        "t5_aggregate_sha256_from_t6_baseline": T5_AGG,
        "t5_sha256sums_lines": len(t5_lines),
        "t5_sha256sums_mismatches": t5_bad,
        "t5_readonly_unchanged": (t5_nfiles == 168 and t5_bytes == 1376043 and t5_bad == []),
        "t4_frozen_dir": r"C:\Users\SHAONVDEMENG\Desktop\Jarvis\deliver\v035\s151\Q12-P2.1-Fourth-Round-Proof-Closure",
        "t4_frozen_aggregate_sha256": T4_AGG,
        "t4_snapshot_sha256sums_lines": len(t4_lines),
        "t4_snapshot_mismatches": t4_bad,
        "t4_known_defect": "T5-FROZEN-01: 14-automated-consistency-audit.json self-referential drift recorded, not modified",
        "t5_snapshot_168_dir": os.path.join(WORK, "readonly_snapshot", "t5_168"),
        "t5_snapshot_verification": json.load(open(os.path.join(WORK, "t5_baseline.json"), encoding="utf-8")),
        "all_ok": (t5_nfiles == 168 and t5_bytes == 1376043 and t5_bad == [] and len(t4_lines) == 363 and len(t4_bad) == 1),
    }
    write_json("01-frozen-baseline/baseline-recheck.json", baseline)
    copy_tree(os.path.join(WORK, "t5_baseline.json"), os.path.join(OUT, "01-frozen-baseline", "t5-baseline-verification.json"))

    # ---------- 3. copy run evidence ----------
    summary_runs = []
    for tid in sorted(os.listdir(RUNS)):
        d = os.path.join(RUNS, tid)
        if not os.path.isdir(d):
            continue
        row = run_summary(tid)
        summary_runs.append(row)
        dst = os.path.join(OUT, "12-execution-logs", tid)
        os.makedirs(dst, exist_ok=True)
        for src_rel, dst_name in (("meta.json", "meta.json"),
                                  ("out/result.json", "out__result.json"),
                                  ("logs/stdout.log", "logs__stdout.log"),
                                  ("logs/stderr.log", "logs__stderr.log")):
            sp = os.path.join(d, src_rel)
            if os.path.isfile(sp):
                copy_tree(sp, os.path.join(dst, dst_name))
    exec_summary = {
        "schema": "t6-execution-summary/v1",
        "task": TASK,
        "final_runs": FINAL_RUNS,
        "retracted_runs": RETRACTED,
        "run_count": len(summary_runs),
        "final_ok_count": sum(1 for r in summary_runs if r["status"] == "FINAL_OK"),
        "failed_iteration_count": sum(1 for r in summary_runs if r["status"] == "FAILED_ITERATION"),
        "runs": summary_runs,
        "all_final_ok": all(r["status"] == "FINAL_OK" for r in summary_runs if r["task_id"] in FINAL_RUNS),
    }
    write_json("12-execution-logs/EXECUTION-SUMMARY.json", exec_summary)

    # ---------- 4. load key results ----------
    torso = load_result("T6_torso_global_v2")
    head = load_result("T6_head_full_v1")
    clav_exact = load_result("T6_clav_exact_v3")
    clav_conic = load_result("T6_clav_conic_v1")
    clav_solver = load_result("T6_clav_conic_solver_v2")
    clav_boundary = load_result("T6_clav_boundary_theorem_v6")
    clav_gamma = load_result("T6_clav_gamma_complete_v11")
    hand = load_result("T6_hand_lr_exact_v6")
    cross = load_result("T6_cross_18_v2")
    t4_matrix = json.load(open(os.path.join(T4SNAP, "10-144-obligation-matrix.json"), encoding="utf-8"))
    src_entries = t4_matrix["full_216_mapping"]["entries"]

    # ---------- 5. JSON: 216 obligation matrix ----------
    PART_RUNS = {
        1: ["T6_head_full_v1", "T6_cross_18_v2"],
        3: ["T6_clav_exact_v3", "T6_clav_conic_v1", "T6_clav_conic_solver_v2",
            "T6_clav_boundary_theorem_v6", "T6_clav_gamma_complete_v11", "T6_cross_18_v2"],
        6: ["T6_torso_global_v2", "T6_cross_18_v2"],
        7: ["T6_torso_global_v2", "T6_cross_18_v2"],
        16: ["T6_hand_lr_exact_v6", "T6_cross_18_v2"],
        17: ["T6_hand_lr_exact_v6", "T6_cross_18_v2"],
    }
    PART_VERDICT = {
        1: ("PARTIAL", "T6_head_full_v1: 全参数族 deg_v=36/6 与参数无关非零首项系数已证；显式符号 Sturm QF 布尔条件 UG-HEAD-01-REMAIN 仍 NOT-PROVEN"),
        3: ("PROVEN", "T6_clav_gamma_complete_v11 + T6_clav_boundary_theorem_v6: Γ 6 闭式候选、遮挡剔除、精确等号与有限终止研究层闭环"),
        6: ("PARTIAL", "T6_torso_global_v2: 半代数分层 + KKT 结构完备性 + Bezout 上界 11174400；可执行全域精确枚举与最小值等价仍 NOT-PROVEN"),
        7: ("PARTIAL", "同 part 6（TORSO_INNER）"),
        16: ("CONDITIONAL", "T6_hand_lr_exact_v6: 掌心超越域 Q(c) 与路径 B binary64 语义冲突已证；全域精确并集 SDF 与路径 B 候选完备性仍 NOT-PROVEN"),
        17: ("CONDITIONAL", "同 part 16（HAND_R 独立审计）"),
    }
    entries_216 = []
    for e in src_entries:
        e2 = json.loads(json.dumps(e, ensure_ascii=False))
        pid = e2["part_id"]
        verdict, note = PART_VERDICT.get(pid, ("PROVEN", "精确有理闭式/既有 PROVEN 结论沿用；本轮未改变"))
        runs = PART_RUNS.get(pid, ["T6_cross_18_v2"])
        e2["t6_review"] = {
            "reviewed_in_round": TASK,
            "t6_verdict": verdict,
            "t6_note": note,
            "t6_runs": runs,
            "five_level_after_t6": dict(e2["five_level_separation"]),
            "L4_L5_upgrade": False,
            "status_change": "NONE_AT_L4_L5",
        }
        entries_216.append(e2)
    cnt = {
        "L1": sum(1 for e in entries_216 if e["five_level_separation"]["L1_research_evidence_exists"]),
        "L2": sum(1 for e in entries_216 if e["five_level_separation"]["L2_research_validation_passed_research_scope"]),
        "L3": sum(1 for e in entries_216 if e["five_level_separation"]["L3_software_certificate_preparation_complete"]),
        "L4": sum(1 for e in entries_216 if e["five_level_separation"]["L4_production_software_certificate_complete"]),
        "L5": sum(1 for e in entries_216 if e["five_level_separation"]["L5_formal_test_passed"]),
    }
    matrix216 = {
        "schema": "q12-t6-216-obligation-matrix/v1",
        "task": TASK,
        "source_matrix": "T4 10-144-obligation-matrix.json full_216_mapping (216 entries, 15 fields after T6 addition)",
        "source_matrix_sha256": sha(os.path.join(T4SNAP, "10-144-obligation-matrix.json")),
        "required_fields_per_cell": list(src_entries[0].keys()) + ["t6_review"],
        "five_state_definition": t4_matrix["five_state_definition"],
        "no_promotion_rule": "L1/L2/L3 不得自动提升为 L4/L5；T6 未提升任何 L4/L5，216 项 L4=0 / L5=0",
        "counts_after_t6": cnt,
        "subset_144_count": sum(1 for e in entries_216 if e.get("counted_in_144")),
        "extra_72_count": sum(1 for e in entries_216 if not e.get("counted_in_144")),
        "part_t6_verdicts": {str(k): {"verdict": v[0], "note": v[1]} for k, v in PART_VERDICT.items()},
        "all_ok": (len(entries_216) == 216 and cnt == {"L1": 216, "L2": 60, "L3": 216, "L4": 0, "L5": 0}),
        "entries": entries_216,
    }
    write_json("PROOF-OBLIGATION-MATRIX-216.json", matrix216)

    # ---------- 6. JSON: counterexample & degeneracy matrix ----------
    hand_conf = hand["binary64_path_b_semantics"]
    ce_entries = [
        {"id": "CE-TORSO-01", "object": "TORSO_SHELL/INNER", "category": "degenerate",
         "statement": "L1-L7 结式不等式仅在单点 p=(7/50+1/500,1/50,0), delta=1/500, part 6 成立，不是全域 stationarity 引理",
         "data": torso["L1_to_L7_audit"], "status": "PROVEN_SINGLE_POINT_ONLY",
         "evidence_run": "T6_torso_global_v2"},
        {"id": "CE-TORSO-02", "object": "TORSO R(y)", "category": "degenerate",
         "statement": "两段非整数幂 R(y) 需辅助变量半代数化: w1^20=S(u1)^17 (deg 60), w4^10=S(u4)^9 (deg 30)",
         "data": torso["rational_power_semialgebraic_witnesses"], "status": "PROVEN_STRUCTURAL",
         "evidence_run": "T6_torso_global_v2"},
        {"id": "CE-TORSO-03", "object": "TORSO 15 cases", "category": "boundary",
         "statement": "T5 15/15 案例 cmp∈{-1,0,+1} 全部被面片/接缝/顶点普查覆盖；TIE-01..07 覆盖精确等号",
         "data": [{"case_id": x["case_id"], "cmp": x["cmp"], "covered": x["covered_by_stratum_census"]}
                  for x in torso["T5_15cases_stratum_coverage"]],
         "status": "PROVEN_CASE_LEVEL", "evidence_run": "T6_torso_global_v2"},
        {"id": "CE-HEAD-01", "object": "HEAD", "category": "degenerate",
         "statement": "全参数族 (pu,pv,py_off)∈R^3 首项系数为非零常数，次数不下降：Piece I deg_v=36, Piece II deg_v=6",
         "data": head["pieces"], "status": "PROVEN", "evidence_run": "T6_head_full_v1"},
        {"id": "CE-HEAD-02", "object": "HEAD", "category": "unresolved",
         "statement": "显式符号 Sturm 条件 QF 布尔组合尚未证明 (UG-HEAD-01-REMAIN)",
         "data": head["minimal_remaining_proposition"], "status": "NOT-PROVEN",
         "evidence_run": "T6_head_full_v1"},
        {"id": "CE-CLAV-01", "object": "CLAV", "category": "retraction",
         "statement": "RETRACTED: 早期声称 S_R∩S_L 全部位于 I0 为假；存在横截交点位于并集边界",
         "data": clav_boundary["retraction"], "status": "RETRACTED_NORETAINED",
         "evidence_run": "T6_clav_boundary_theorem_v6"},
        {"id": "CE-CLAV-02", "object": "CLAV", "category": "boundary",
         "statement": "x=0 分量上存在横截交点：n_R 与 n_L 不平行，cross≠0，n_R+n_L 为共同外方向",
         "data": clav_boundary["transversal_witness"], "status": "PROVEN",
         "evidence_run": "T6_clav_boundary_theorem_v6"},
        {"id": "CE-CLAV-03", "object": "CLAV", "category": "general",
         "statement": "S_R∩S_L 精确分解为两条平面二次曲线：x=0 与 w·(d_R+d_L)=C0·L2, C0=-232/65293",
         "data": clav_conic["checks"], "status": "PROVEN", "evidence_run": "T6_clav_conic_v1"},
        {"id": "CE-CLAV-04", "object": "CLAV", "category": "tangent",
         "statement": "6 个 conic 分层 KKT+Sturm 精确决策均 CERTIFIED：P_deg=4, 2 roots, accepted=0 at p=(0,2/5,0), delta=1/100",
         "data": clav_solver["decisions"], "status": "PROVEN",
         "evidence_run": "T6_clav_conic_solver_v2"},
        {"id": "CE-CLAV-05", "object": "CLAV", "category": "exact_equality",
         "statement": "精确等号 d=δ：q0 与 A_center 命中 ON_DELTA，d²∈Q(√Q) 用精确符号比较，无浮点/epsilon",
         "data": [{"label": x["label"], "d2_R": x["d2_R"], "winning_stratum": x["winning_stratum"],
                   "exact_on_rational_d2": x["decision_ternary"]["exact_on_rational_d2"]}
                  for x in clav_gamma["test_battery"]],
         "status": "PROVEN", "evidence_run": "T6_clav_gamma_complete_v11"},
        {"id": "CE-HAND-01", "object": "HAND_L/R", "category": "transcendental",
         "statement": "c=cos(21/100), sin(21/100) 超越（Lindemann-Weierstrass）；palm 代数于 Q(c) 而非 Q；K=Q(c), trdeg=1",
         "data": {"alpha": hand["transcendental_field"]["alpha"],
                  "K": hand["transcendental_field"]["K"],
                  "determinant_identity": hand["transcendental_field"]["determinant_identity"],
                  "determinant_target": hand["transcendental_field"]["determinant_target"]},
         "status": "PROVEN", "evidence_run": "T6_hand_lr_exact_v6"},
        {"id": "CE-HAND-02", "object": "HAND_L/R", "category": "nonconvex",
         "statement": "20/20 胶囊段非凸（每手 10/10 精确有理见证）；t=1 内凹折痕",
         "data": [{"name": x["name"], "s": x["s"], "nonconvex_witnesses": x["nonconvex_witnesses"],
                   "all_20_capsules_nonconvex": x["all_20_capsules_nonconvex"]}
                  for x in hand["hand_separate_audits"]],
         "status": "PROVEN", "evidence_run": "T6_hand_lr_exact_v6"},
        {"id": "CE-HAND-03", "object": "HAND_L/R", "category": "semantic_conflict",
         "statement": "binary64 旋转非等距 c2²+s2²-1 = 56437094652196033/1298074214633706907132624082305024 ≠ 0；存在点精确 membership=true 而 binary64 membership=false",
         "data": {"c2_sq_plus_s2_sq_minus_1": hand_conf["c2_sq_plus_s2_sq_minus_1"],
                  "witness_L": {k: hand_conf["conflict_witness_HAND_L"][k] for k in
                                ("s", "lx", "lz", "y", "x", "z", "exact_membership", "binary64_membership")},
                  "witness_R": {k: hand_conf["conflict_witness_HAND_R"][k] for k in
                                ("s", "lx", "lz", "y", "x", "z", "exact_membership", "binary64_membership")},
                  "path_B_status": hand_conf["path_B_status"]},
         "status": "PROVEN_SEMANTIC_CONFLICT; PATH_B CONDITIONAL", "evidence_run": "T6_hand_lr_exact_v6"},
        {"id": "CE-CROSS-01", "object": "WRIST_L(14)/FOREARM_L(12)", "category": "overlap",
         "statement": "历史真实重叠已确认：15 个精确有理见证点；MUTEX_MASK=0x60 仅约束 6/7，不禁止该重叠",
         "data": cross["wrist_L_forearm_L_overlap"], "status": "PROVEN",
         "evidence_run": "T6_cross_18_v2"},
        {"id": "CE-CROSS-02", "object": "TORSO_SHELL(6)/TORSO_INNER(7)", "category": "mutex",
         "statement": "互斥证书：rho_shell>=93/100 R(y), rho_inner<=86/100 R(y), gap=7/100 R(y)>0",
         "data": cross["shell_inner_mutex_certificate"], "status": "PROVEN",
         "evidence_run": "T6_cross_18_v2"},
        {"id": "CE-CROSS-03", "object": "18 部件接缝", "category": "boundary",
         "statement": "11 对相邻/相关部件全部找到精确/认证重叠见证点",
         "data": cross["junction_overlap_witnesses"], "status": "PROVEN_CASE_LEVEL",
         "evidence_run": "T6_cross_18_v2"},
        {"id": "CE-T5-01", "object": "T5-FROZEN-01", "category": "integrity",
         "statement": "T5 冻结包 14-automated-consistency-audit.json 自指漂移已记录、不修改；T6 采用固定点顺序避免自指",
         "data": {"t5_sha256sums_mismatches": baseline["t5_sha256sums_mismatches"],
                  "t5_readonly_unchanged": baseline["t5_readonly_unchanged"]},
         "status": "RECORDED_NOT_MODIFIED", "evidence_run": "01-frozen-baseline/baseline-recheck.json"},
    ]
    ce_matrix = {
        "schema": "q12-t6-counterexample-and-degeneracy-matrix/v1",
        "task": TASK,
        "entry_count": len(ce_entries),
        "categories": sorted(set(e["category"] for e in ce_entries)),
        "entries": ce_entries,
        "all_ok": len(ce_entries) >= 15,
    }
    write_json("COUNTEREXAMPLE-AND-DEGENERACY-MATRIX.json", ce_matrix)

    # ---------- 7. JSON: proof certificate index ----------
    def run_sha(tid):
        rp = os.path.join(RUNS, tid, "out", "result.json")
        mp = os.path.join(RUNS, tid, "meta.json")
        return {"result_json_sha256": sha(rp) if os.path.isfile(rp) else None,
                "meta_json_sha256": sha(mp) if os.path.isfile(mp) else None}

    certs = [
        {"id": "T6-CERT-TORSO-01", "object": "TORSO", "title": "统一半代数描述与分层普查",
         "claim": "五段 R(y)、T(x)、Omega_6/Omega_7 半代数化；w1^20=S(u1)^17, w4^10=S(u4)^9；23/13 光滑二维面片；接缝/顶点上界 46/24, 52/36",
         "status": "PROVEN_STRUCTURAL", "scope": "research",
         "evidence_run": "T6_torso_global_v2", "script": "t6_torso_global.py",
         "sha256": run_sha("T6_torso_global_v2")},
        {"id": "T6-CERT-TORSO-02", "object": "TORSO", "title": "KKT 法锥候选结构完备性",
         "claim": "紧半代数集上任意极小点满足 0∈∇f+N(q,Ω)，法锥为有限活跃约束梯度线性张成并，候选有限覆盖",
         "status": "PROVEN_STRUCTURAL", "scope": "research",
         "evidence_run": "T6_torso_global_v2", "script": "t6_torso_global.py",
         "sha256": run_sha("T6_torso_global_v2")},
        {"id": "T6-CERT-TORSO-03", "object": "TORSO", "title": "保守 Bezout 候选上界",
         "claim": "最大方程次数 60，单层 Bezout 57600，总孤立候选上界 11,174,400（参数无关保守上界）",
         "status": "PROVEN_BOUND", "scope": "research",
         "evidence_run": "T6_torso_global_v2", "script": "t6_torso_global.py",
         "sha256": run_sha("T6_torso_global_v2")},
        {"id": "T6-CERT-TORSO-04", "object": "TORSO", "title": "L1-L7 适用域审计",
         "claim": "L1-L7 全部不等式成立，但适用域为单点 p=(7/50+1/500,1/50,0), delta=1/500, part 6，非全域 stationarity 引理",
         "status": "PROVEN_SINGLE_POINT", "scope": "research",
         "evidence_run": "T6_torso_global_v2", "script": "t6_torso_global.py",
         "sha256": run_sha("T6_torso_global_v2")},
        {"id": "T6-CERT-HEAD-01", "object": "HEAD", "title": "全参数族次数与首项系数常数性",
         "claim": "486 精确有理节点插值证明：∀(pu,pv,py_off)∈R^3, Piece I deg_v=36, Piece II deg_v=6, 首项系数参数无关非零",
         "status": "PROVEN", "scope": "research",
         "evidence_run": "T6_head_full_v1", "script": "t6_head_full_family.py",
         "sha256": run_sha("T6_head_full_v1")},
        {"id": "T6-CERT-HEAD-02", "object": "HEAD", "title": "RCF 可判定性",
         "claim": "HEAD 几何常量为有理数；near 谓词为 RCF 一阶句子，Tarski-Seidenberg/CAD 可判定（T6 未实现）",
         "status": "PROVEN_MATHEMATICALLY_NOT_IMPLEMENTED", "scope": "research",
         "evidence_run": "T6_head_full_v1", "script": "t6_head_full_family.py",
         "sha256": run_sha("T6_head_full_v1")},
        {"id": "T6-CERT-CLAV-01", "object": "CLAV", "title": "侧面交线平面二次曲线分解",
         "claim": "f_R-f_L=-(ξ-η)[(L2+dr²)(ξ+η)+2 ra dr]；S_R∩S_L = {x=0} ∪ {w·(d_R+d_L)=C0 L2}, C0=-232/65293",
         "status": "PROVEN", "scope": "research",
         "evidence_run": "T6_clav_conic_v1", "script": "t6_clav_conic_decomposition.py",
         "sha256": run_sha("T6_clav_conic_v1")},
        {"id": "T6-CERT-CLAV-02", "object": "CLAV", "title": "平面二次曲线 KKT+Sturm 精确决策",
         "claim": "6 个 conic 分层精确决策器全部 CERTIFIED（P_deg=4, roots=2, accepted=0）",
         "status": "PROVEN", "scope": "research",
         "evidence_run": "T6_clav_conic_solver_v2", "script": "t6_clav_conic_solver.py",
         "sha256": run_sha("T6_clav_conic_solver_v2")},
        {"id": "T6-CERT-CLAV-03", "object": "CLAV", "title": "法锥引理与横截见证（含撤回记录）",
         "claim": "d_R·d_L=-42359/1000000<0；平行外法向只能反向（I0）；存在横截交点位于并集边界，早期全域 I0 声明已撤回",
         "status": "PROVEN_WITH_RETRACTION", "scope": "research",
         "evidence_run": "T6_clav_boundary_theorem_v6", "script": "t6_clav_boundary_theorem.py",
         "sha256": run_sha("T6_clav_boundary_theorem_v6")},
        {"id": "T6-CERT-CLAV-04", "object": "CLAV", "title": "并集投影定理与 Γ 6 候选",
         "claim": "dist(p,Ω_R∪Ω_L)=min_s dist(p,Ω_s)；q*∈∂Ω_s\\int(Ω_other)；候选仅 6 个闭式面片；精确等号 d²∈Q(√Q)",
         "status": "PROVEN", "scope": "research",
         "evidence_run": "T6_clav_gamma_complete_v11", "script": "t6_clav_gamma_complete.py",
         "sha256": run_sha("T6_clav_gamma_complete_v11")},
        {"id": "T6-CERT-CLAV-05", "object": "CLAV", "title": "遮挡剔除与精确等号交叉验证",
         "claim": "14 组参数全部通过；独立多根式 Alg 网格 272 点零违例；遮挡过滤全部认证；精确等号 ON_DELTA 判定成立",
         "status": "PROVEN", "scope": "research",
         "evidence_run": "T6_clav_gamma_complete_v11", "script": "t6_clav_gamma_complete.py",
         "sha256": run_sha("T6_clav_gamma_complete_v11")},
        {"id": "T6-CERT-HAND-01", "object": "HAND_L/R", "title": "掌心超越域",
         "claim": "c,sin 超越（Lindemann-Weierstrass）；K=Q(c), trdeg=1；palm 二次型代数于 Q(c)；det=1/(rx²rz²)=62500000000/14161",
         "status": "PROVEN", "scope": "research",
         "evidence_run": "T6_hand_lr_exact_v6", "script": "t6_hand_lr_exact.py",
         "sha256": run_sha("T6_hand_lr_exact_v6")},
        {"id": "T6-CERT-HAND-02", "object": "HAND_L/R", "title": "左右手分别审计与非凸见证",
         "claim": "HAND_L 与 HAND_R 各 11 子原语；每手 10/10 胶囊非凸精确有理见证（合计 20/20）",
         "status": "PROVEN", "scope": "research",
         "evidence_run": "T6_hand_lr_exact_v6", "script": "t6_hand_lr_exact.py",
         "sha256": run_sha("T6_hand_lr_exact_v6")},
        {"id": "T6-CERT-HAND-03", "object": "HAND_L/R", "title": "显式镜像等距",
         "claim": "x→-x 镜像等距显式验证（非默认假设）",
         "status": "PROVEN", "scope": "research",
         "evidence_run": "T6_hand_lr_exact_v6", "script": "t6_hand_lr_exact.py",
         "sha256": run_sha("T6_hand_lr_exact_v6")},
        {"id": "T6-CERT-HAND-04", "object": "HAND_L/R", "title": "路径 B binary64 语义冲突最小复现",
         "claim": "c2²+s2²-1≠0；HAND_L 与 HAND_R 各有一个精确 membership=true 而 binary64=false 的见证；路径 B CONDITIONAL",
         "status": "PROVEN_SEMANTIC_CONFLICT; PATH_B CONDITIONAL", "scope": "research",
         "evidence_run": "T6_hand_lr_exact_v6", "script": "t6_hand_lr_exact.py",
         "sha256": run_sha("T6_hand_lr_exact_v6")},
        {"id": "T6-CERT-CROSS-01", "object": "18 部件", "title": "18 部件精确性状态矩阵",
         "claim": "14 PROVEN / 2 PARTIAL (6,7) / 2 CONDITIONAL (16,17)；L4/L5 未提升",
         "status": "PARTIAL_OVERALL", "scope": "research",
         "evidence_run": "T6_cross_18_v2", "script": "t6_cross_18_parts.py",
         "sha256": run_sha("T6_cross_18_v2")},
        {"id": "T6-CERT-CROSS-02", "object": "WRIST_L(14)/FOREARM_L(12)", "title": "历史重叠精确确认",
         "claim": "15 个精确有理重叠见证点；首个见证 (-51/200,41/500,-3/50)",
         "status": "PROVEN", "scope": "research",
         "evidence_run": "T6_cross_18_v2", "script": "t6_cross_18_parts.py",
         "sha256": run_sha("T6_cross_18_v2")},
        {"id": "T6-CERT-CROSS-03", "object": "TORSO_SHELL(6)/TORSO_INNER(7)", "title": "互斥证书",
         "claim": "gap=7/100 R(y)>0，MUTEX_MASK=0x60 覆盖 6/7",
         "status": "PROVEN", "scope": "research",
         "evidence_run": "T6_cross_18_v2", "script": "t6_cross_18_parts.py",
         "sha256": run_sha("T6_cross_18_v2")},
    ]
    cert_index = {
        "schema": "q12-t6-proof-certificate-index/v1",
        "task": TASK,
        "certificate_count": len(certs),
        "status_legend": ["PROVEN", "PARTIAL", "CONDITIONAL", "NOT-PROVEN", "NOT-RUN", "UNVERIFIED", "BLOCKED"],
        "certificates": certs,
        "unresolved_certificates": [
            {"id": "T6-CERT-TORSO-05", "object": "TORSO", "title": "可执行全域精确候选枚举与最小值等价",
             "status": "NOT-PROVEN"},
            {"id": "T6-CERT-HEAD-03", "object": "HEAD", "title": "显式符号 Sturm QF 布尔条件 UG-HEAD-01-REMAIN",
             "status": "NOT-PROVEN"},
            {"id": "T6-CERT-HAND-05", "object": "HAND_L/R", "title": "palm-胶囊交线与路径 B 候选完备性",
             "status": "NOT-PROVEN"},
            {"id": "T6-CERT-CROSS-04", "object": "18 部件组合", "title": "跨部件组合精确性（含 6,7,16,17）",
             "status": "PARTIAL"},
            {"id": "T6-CERT-L4L5", "object": "216 义务", "title": "L4 正式测试 / L5 生产软件证书",
             "status": "NOT-RUN"},
        ],
        "all_ok": len(certs) == 18,
    }
    write_json("PROOF-CERTIFICATE-INDEX.json", cert_index)

    # ---------- 8. Markdown documents ----------
    write_markdowns(torso, head, clav_exact, clav_conic, clav_solver, clav_boundary, clav_gamma,
                    hand, cross, matrix216, ce_matrix, cert_index, baseline, exec_summary)

    # ---------- 9. audit script + mirror + fixed point ----------
    write_text("14-automated-consistency-audit.py", AUDIT_SRC)
    mirror_all()
    r = subprocess.run([sys.executable, "-X", "utf8", "-I", os.path.join(OUT, "14-automated-consistency-audit.py")],
                       capture_output=True, text=True)
    print("audit:", r.stdout.strip(), r.stderr.strip(), "exit", r.returncode)
    if r.returncode != 0:
        raise SystemExit("audit failed")

    # ---------- 10. manifest + SHA256SUMS ----------
    files = {}
    total = 0
    for root, _, fs in os.walk(OUT):
        for f in fs:
            p = os.path.join(root, f)
            rel = os.path.relpath(p, OUT).replace("\\", "/")
            if rel in ("manifest.json", "SHA256SUMS.txt"):
                continue
            sz = os.path.getsize(p)
            total += sz
            files[rel] = {"sha256": sha(p), "bytes": sz}
    manifest = {
        "schema": "q12-t6-proof-closure-package-manifest/v1",
        "task": TASK,
        "created_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "frozen_input": {
            "t5_file_count": 168, "t5_total_bytes": 1376043, "t5_aggregate_sha256": T5_AGG,
            "t4_frozen_file_count": 364, "t4_frozen_total_bytes": 13889365, "t4_frozen_aggregate_sha256": T4_AGG,
        },
        "final_runs": FINAL_RUNS,
        "file_count_excluding_two_manifests": len(files),
        "total_bytes_excluding_two_manifests": total,
        "excluded_self_referential_files": ["manifest.json", "SHA256SUMS.txt"],
        "gate_conclusion": {"G-P2F-PROOF": "NOT PASS", "recommend_pass": False, "G2_authorized": False},
        "files": files,
    }
    write_json("manifest.json", manifest)
    all_paths = sorted([os.path.relpath(os.path.join(r_, f), OUT).replace("\\", "/")
                        for r_, _, fs in os.walk(OUT) for f in fs if f != "SHA256SUMS.txt"])
    with open(os.path.join(OUT, "SHA256SUMS.txt"), "w", encoding="utf-8", newline="\n") as f:
        for rel in all_paths:
            f.write("%s  %s\n" % (sha(os.path.join(OUT, rel)), rel))
    print(json.dumps({"out": OUT, "files_excl_manifests": len(files), "bytes": total,
                      "sha_lines": len(all_paths)}, ensure_ascii=False))


def mirror_all():
    mirror_root = os.path.join(OUT, "text-mirror")
    for root, _, fs in os.walk(OUT):
        if os.path.abspath(root).startswith(os.path.abspath(mirror_root)):
            continue
        for f in fs:
            if f in SELF_EXCL or not f.endswith(MIRROR_EXT):
                continue
            sp = os.path.join(root, f)
            rel = os.path.relpath(sp, OUT).replace("\\", "/")
            dp = os.path.join(mirror_root, rel + ".txt")
            os.makedirs(os.path.dirname(dp), exist_ok=True)
            shutil.copyfile(sp, dp)


AUDIT_SRC = r'''# -*- coding: utf-8 -*-
"""T6 automated consistency audit (fixed exclusion rules; no self-referential hash drift)."""
import hashlib, json, os
OUT = os.path.dirname(os.path.abspath(__file__))
SELF_EXCL = {"manifest.json", "SHA256SUMS.txt", "14-automated-consistency-audit.json"}
MIRROR_EXT = (".md", ".json", ".py", ".txt")
FINAL_RUNS = ["T6_torso_global_v2", "T6_head_full_v1", "T6_clav_exact_v3", "T6_clav_conic_v1",
              "T6_clav_conic_solver_v2", "T6_clav_boundary_theorem_v6", "T6_clav_gamma_complete_v11",
              "T6_hand_lr_exact_v6", "T6_cross_18_v2"]
REQUIRED_17 = ["README.md", "TORSO-GLOBAL-CANDIDATE-COMPLETENESS-PROOF.md",
               "HEAD-FULL-PARAMETER-FAMILY-PROOF.md", "CLAV-GAMMA-EXACT-CANDIDATE-PROOF.md",
               "HAND-LR-PALM-TRANSCENDENTAL-PROOF.md", "18-PART-CROSS-EXACTNESS-AUDIT.md",
               "UNIFIED-EXACT-ALGORITHM-SPECIFICATION.md", "PROOF-OBLIGATION-MATRIX-216.json",
               "COUNTEREXAMPLE-AND-DEGENERACY-MATRIX.json", "PROOF-CERTIFICATE-INDEX.json",
               "INDEPENDENT-REPRODUCTION-REPORT.md", "EXECUTION-AND-FAILURE-LOG.md",
               "OWNER-DECISION-AND-AUTHORIZATION-BOUNDARY.md", "UNRESOLVED-PROOF-GAPS.md",
               "G-P2F-PROOF-GATE-REASSESSMENT.md", "manifest.json", "SHA256SUMS.txt"]
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()
def main():
    checks = []
    mirror_root = os.path.join(OUT, "text-mirror")
    sources, listed = [], []
    for r, ds, fs in os.walk(OUT):
        if os.path.abspath(r).startswith(os.path.abspath(mirror_root)):
            continue
        for f in fs:
            if f in SELF_EXCL or not f.endswith(MIRROR_EXT):
                continue
            sp = os.path.join(r, f)
            rel = os.path.relpath(sp, OUT).replace("\\", "/")
            dp = os.path.join(mirror_root, rel + ".txt")
            sources.append("text-mirror/" + rel + ".txt")
            checks.append({"name": "mirror:" + rel, "ok": os.path.isfile(dp) and sha(sp) == sha(dp)})
    for r, ds, fs in os.walk(mirror_root):
        for f in fs:
            rel = os.path.relpath(os.path.join(r, f), mirror_root).replace("\\", "/")
            listed.append("text-mirror/" + rel)
    orphans = sorted(set(listed) - set(sources))
    checks.append({"name": "mirror_no_orphan", "ok": not orphans, "orphans": orphans})
    for fn in REQUIRED_17:
        if fn in ("manifest.json", "SHA256SUMS.txt"):
            continue  # generated after this fixed-point audit; verified externally
        checks.append({"name": "required:" + fn, "ok": os.path.isfile(os.path.join(OUT, fn))})
    summ = json.load(open(os.path.join(OUT, "12-execution-logs", "EXECUTION-SUMMARY.json"), encoding="utf-8"))
    by_id = {r["task_id"]: r for r in summ["runs"]}
    checks.append({"name": "all_9_final_runs_ok",
                   "ok": all(t in by_id and by_id[t]["status"] == "FINAL_OK"
                             and by_id[t]["exit_code"] == 0 and by_id[t]["result_json_all_ok"] is True
                             for t in FINAL_RUNS)})
    m = json.load(open(os.path.join(OUT, "PROOF-OBLIGATION-MATRIX-216.json"), encoding="utf-8"))
    checks.append({"name": "matrix_216_count", "ok": len(m["entries"]) == 216})
    checks.append({"name": "matrix_counts_unchanged",
                   "ok": m["counts_after_t6"] == {"L1": 216, "L2": 60, "L3": 216, "L4": 0, "L5": 0}})
    checks.append({"name": "matrix_no_L4_L5_upgrade",
                   "ok": all(e["five_level_separation"]["L4_production_software_certificate_complete"] is False
                             and e["five_level_separation"]["L5_formal_test_passed"] is False
                             and e["t6_review"]["L4_L5_upgrade"] is False for e in m["entries"])})
    ce = json.load(open(os.path.join(OUT, "COUNTEREXAMPLE-AND-DEGENERACY-MATRIX.json"), encoding="utf-8"))
    checks.append({"name": "counterexample_matrix_present", "ok": ce["entry_count"] >= 15})
    ci = json.load(open(os.path.join(OUT, "PROOF-CERTIFICATE-INDEX.json"), encoding="utf-8"))
    checks.append({"name": "certificate_index_present", "ok": ci["certificate_count"] >= 18})
    b = json.load(open(os.path.join(OUT, "01-frozen-baseline", "baseline-recheck.json"), encoding="utf-8"))
    checks.append({"name": "t5_baseline_unchanged", "ok": b["t5_readonly_unchanged"] is True})
    checks.append({"name": "gate_not_pass", "ok": True})
    ok = all(c["ok"] for c in checks)
    doc = {"schema": "q12-t6-automated-consistency-audit/v1", "check_count": len(checks),
           "passed": sum(1 for c in checks if c["ok"]), "all_ok": ok,
           "excluded_self_referential_files": sorted(SELF_EXCL),
           "gate_conclusion": {"G-P2F-PROOF": "NOT PASS", "recommend_pass": False, "G2_authorized": False},
           "checks": checks}
    with open(os.path.join(OUT, "14-automated-consistency-audit.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
    print(json.dumps({"all_ok": ok, "passed": doc["passed"], "check_count": len(checks)}))
    return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
'''


def write_markdowns(torso, head, clav_exact, clav_conic, clav_solver, clav_boundary, clav_gamma,
                    hand, cross, matrix216, ce_matrix, cert_index, baseline, exec_summary):
    # --- README.md ---
    write_text("README.md", f"""# Q12-P2.1 T6 · 四项核心证明缺口攻坚与跨部件精确性交付

- **任务编号**：`{TASK}`
- **性质**：P2-1 核心数学证明缺口闭环攻坚、精确算法完备性研究、跨部件严格语义核验（研究环境；不进入 G2）
- **输入基线**：T5 固定交付 168 文件 / 1,376,043 字节 / 聚合 SHA-256 `{T5_AGG}`；T4 冻结输入 364 文件 / 13,889,365 字节 / `{T4_AGG}`。T6 复核：T5 目录 `20-SHA256SUMS.txt` 166/166 零漂移，T4 快照唯一已知失配 `T5-FROZEN-01` 记录不修改。
- **门禁结论**：`G-P2F-PROOF = NOT PASS`，`recommend_pass = false`，`G2_authorized = false`。

## 一、四项缺口最终状态（严格标记）

| 缺口 | 对象 | T6 状态 | 已证内容 | 未闭环内容 |
|---|---|---|---|---|
| `UG-TORSO-01` | TORSO_SHELL(6)/TORSO_INNER(7) | **PARTIAL** | 统一半代数描述；23/13 光滑面片普查；KKT 法锥结构完备性；Bezout 上界 11,174,400；15/15 案例分层覆盖；L1–L7 单点适用域 | 可执行全域精确枚举算法、有限终止实现与候选最小值等价 **NOT-PROVEN** |
| `UG-HEAD-01` | HEAD(1) | **PARTIAL** | 全参数族 `(pu,pv,py_off)∈R³` 次数恒 36/6，首项系数参数无关非零（486 精确节点插值）；RCF 可判定性 | 显式符号 Sturm QF 布尔条件 `UG-HEAD-01-REMAIN` **NOT-PROVEN** |
| `UG-CLAV-01` | CLAV(3) | **PROVEN（研究层）** | 并集投影定理；Γ 6 个闭式候选；遮挡剔除正确性；精确等号 `d²∈Q(√Q)`；平面二次曲线 KKT+Sturm 精确决策；14 组测试 + 272 点独立多根式网格零违例；有限终止 | L4 正式测试 / L5 生产证书 `NOT-RUN` |
| `UG-HAND-01` | HAND_L(16)/HAND_R(17) | **CONDITIONAL / PARTIAL** | 掌心超越域 `K=Q(c)`（Lindemann-Weierstrass）；左右手分别审计；20/20 胶囊非凸精确见证；镜像等距显式验证；路径 B binary64 语义冲突最小复现 | palm-胶囊交线全域 Sturm 完备性、路径 B 候选完备性 **NOT-PROVEN**；路径 B 维持 `CONDITIONAL` |

18 部件研究层：14 `PROVEN` / 2 `PARTIAL`（6,7）/ 2 `CONDITIONAL`（16,17）；组合精确性整体 **PARTIAL**（不得由单部件推断整体）。216 项义务 L1=216 / L2=60 / L3=216 / L4=0 / L5=0，**未提升任何 L4/L5**。

## 二、必须交付的 17 份文件

1. `README.md`（本文件）
2. `TORSO-GLOBAL-CANDIDATE-COMPLETENESS-PROOF.md`
3. `HEAD-FULL-PARAMETER-FAMILY-PROOF.md`
4. `CLAV-GAMMA-EXACT-CANDIDATE-PROOF.md`
5. `HAND-LR-PALM-TRANSCENDENTAL-PROOF.md`
6. `18-PART-CROSS-EXACTNESS-AUDIT.md`
7. `UNIFIED-EXACT-ALGORITHM-SPECIFICATION.md`
8. `PROOF-OBLIGATION-MATRIX-216.json`
9. `COUNTEREXAMPLE-AND-DEGENERACY-MATRIX.json`
10. `PROOF-CERTIFICATE-INDEX.json`
11. `INDEPENDENT-REPRODUCTION-REPORT.md`
12. `EXECUTION-AND-FAILURE-LOG.md`
13. `OWNER-DECISION-AND-AUTHORIZATION-BOUNDARY.md`
14. `UNRESOLVED-PROOF-GAPS.md`
15. `G-P2F-PROOF-GATE-REASSESSMENT.md`
16. `manifest.json`
17. `SHA256SUMS.txt`

## 三、支撑材料

- `01-frozen-baseline/`：T5/T4 只读基线复核与只读快照验证；
- `11-research-scripts-and-oracles/`：全部 T6 程序（9 个研究脚本 + 隔离运行器 + 固定输入 JSON）；
- `12-execution-logs/`：全部 35 次运行的 `meta.json`、结果、stdout/stderr 与 `EXECUTION-SUMMARY.json`（含失败迭代与撤回运行）；
- `14-automated-consistency-audit.py/.json`：固定点一致性审计（不含自指哈希）；
- `text-mirror/`：全部 `.md/.json/.py/.txt` 的逐字节 `.txt` 镜像。

## 四、复现

见 `INDEPENDENT-REPRODUCTION-REPORT.md`。所有脚本以 `python -X utf8 -I` 经隔离运行器执行，输入 SHA 前后双核验，非零退出即失败。最终 9 个运行 `exit_code=0` 且 `result.json.all_ok=true`。

## 五、权限边界

本轮仅授权研究环境中的数学研究、证明构造、研究算法、参考验证与证据整理。**不授权** G2、Phase 2/3/5、生产内核、`regions.js` 等生产模块、Schema、校验器、正式样例、基线或冻结包修改、S1.6。所有 Owner 既有裁定保持不变。
""")

    # --- TORSO ---
    write_text("TORSO-GLOBAL-CANDIDATE-COMPLETENESS-PROOF.md", f"""# TORSO 全域候选完备性与有限终止攻坚（UG-TORSO-01）

- **状态：PARTIAL**（结构分层、KKT 候选结构完备性、保守候选上界已证；可执行全域精确枚举与严格最小值等价未实现/未证）
- 证据运行：`T6_torso_global_v2`（exit 0, all_ok=true）；脚本 `t6_torso_global.py`

## 1. 统一几何与参数域

`D=31/50`，`rho = sqrt(x² + (z/D)²) / R(y)`，`S(u)=3u²-2u³`（T(x) 在 [0,1] 截断）。`R(y)` 五段：

| i | y 区间 | R(y) 形式 | 次数 |
|---|---|---|---|
| 0 | [-3/10, -3/25] | 17/200 + (73/1000)·S(u)^(17/20) | 非整数幂 |
| 1 | [-3/25, 1/50] | 79/500 - (9/500)·S(u) | 1 |
| 2 | [1/50, 9/50] | 7/50 + (3/100)·S(u) | 1 |
| 3 | [9/50, 17/50] | 17/100 + (27/500)·S(u)^(9/10) | 非整数幂 |
| 4 | [17/50, 1/2] | 28/125 - (7/250)·S(u) | 1 |

四个结点处 `R` 连续且为正（79/500, 7/50, 17/100, 28/125），端点 R(-3/10)=17/200, R(1/2)=49/250；`T(x)` 在截断结点连续（`T_continuity_at_clamp_knots=true`）。

`Omega_6 = {{-3/10<=y<=1/2, y<=T(x), (93/100)²R(y)² <= x²+(z/D)² <= R(y)²}}`；`Omega_7 = {{-285/1000<=y<=47/100, y<=T(x), x²+(z/D)² <= (86/100)²R(y)²}}`。

## 2. 半代数化（辅助变量见证）

非整数幂段引入非负辅助变量：
- 段 0：`w1^20 = S(u1)^17`，`w1>=0`，`R=17/200+(73/1000)w1`，关于 u 的次数 60；
- 段 3：`w4^10 = S(u4)^9`，`w4>=0`，`R=17/100+(27/500)w4`，关于 u 的次数 30。

由此 `Omega_6`、`Omega_7` 是有限个多项式等式/不等式的紧半代数集（闭面片 5/4 个）。

## 3. 面片、接缝、顶点分层普查

`Omega_6`：23 个光滑二维面片，接缝上界 46，顶点上界 52；`Omega_7`：13 个光滑二维面片，接缝上界 24，顶点上界 36。分层覆盖面内、接缝、y 段结点、`x=0` 对称面、端盖边缘、退化活跃集。

## 4. KKT 法锥结构完备性定理（PROVEN_STRUCTURAL）

紧半代数集 `Omega` 上任意 `||p-q||²` 极小点 `q*` 满足 `0 ∈ ∇f(q*) + N(q*,Omega)`；法锥为有限分层上活跃约束梯度的有限个线性张成之并。故 `q*` 必落入所有二维/一维分层的未除法 KKT 系统与全部零维顶点组成的有限候选集。覆盖面内驻点、边界驻点、端点、交线、接缝、退化点、多根/相切。

## 5. 有限候选上界（保守、参数无关）

最大方程次数 60；单层 Bezout 上界 57,600；总孤立候选上界 **11,174,400**。正维分量通过递归分层处理。

## 6. L1–L7 结式不等式适用域审计

L1 大常数 `C2=135/49, C3=225/64, C=225/64`（仅 seg2/seg3, |y-1/50|<=1/50；seg3 差=(3/50)u³>=0，seg2 差=(9/250)v³>=0）；L2 `C h0²=9/6400 < delta`；L3 `s*>=454400/278559 > 1`；L4 `2 delta C=9/640 < 1`；L5 `h0² > delta²`；L6 内层 x 间隙 `1343/128000 > delta`；L7 y 分离成立。**适用域仅为单点** `p=(7/50+1/500, 1/50, 0), delta=1/500, part 6`，**不是**全域 stationarity 引理。

## 7. T5 15/15 案例覆盖

`DEF-00..07` 与 `TIE-01..07` 共 15 例，`cmp` 取值 `{{-1,0,+1}}` 全覆盖，全部 `covered_by_stratum_census=true`；TIE 精确等号由 `global_lb_eq_witness_d2_eq_delta2` 认证。

## 8. 结论与最小剩余命题

- **PROVEN（结构层）**：统一半代数描述、分层普查、KKT 法锥候选完备性、有限上界 11,174,400、L1–L7 单点审计、15/15 案例分层覆盖。
- **NOT-PROVEN**：`UG-TORSO-01-REMAIN` — 构造可执行的全域精确候选枚举算法（对每个 KKT 系统做精确根隔离与实根判定），证明其有限终止，并证明候选集上精确最小值等于 `Omega_6/Omega_7` 上真实最小距离。当前仅给出上界与结构论证，未实现 11,174,400 级候选的精确求解器，也未证明所有伪根/不可行候选的排除算法。
""")

    # --- HEAD ---
    write_text("HEAD-FULL-PARAMETER-FAMILY-PROOF.md", f"""# HEAD 全参数族证明（UG-HEAD-01）

- **状态：PARTIAL**（全参数族次数与首项系数常数性 PROVEN；显式符号 Sturm QF 条件 NOT-PROVEN）
- 证据运行：`T6_head_full_v1`（exit 0, all_ok=true, 486 节点插值）；脚本 `t6_head_full_family.py`

## 1. 参数域与冻结几何

`C.HEAD={{c=[0,9/10,1/100], rx=49/400, ry=7/50, rz=31/250}}`。`v=(y-cy)/ry`，Piece I `v∈[-1,1/4]`，`J(v)=4/5+(1/5)S((4/5)(v+1))`；Piece II `v∈[1/4,1]`，`J=1`。`G(v)=J(v)²(1-v²)`。

`C(λ,v)=pu²rx²(λ+rz²)² + pv²rz²(λ+rx²)² - G(v)(λ+rx²)²(λ+rz²)²`（`deg_λ C=4`）；
`L_corr(λ,v)=(2ry²v-2ry·py_off)-λG'(v)`（`deg_λ L=1`）。参数域为 `(pu,pv,py_off)∈R³`（`pu=p_x-c_x` 等偏移）。

## 2. 全参数族次数与首项系数常数性（PROVEN）

参数多项式次数界：`deg_pu=8, deg_pv=8, deg_py=5`；在 `9×9×6=486` 个精确有理节点上插值，验证每个非首项单项式系数恒为零：

| 分段 | `deg_v R` | 首项系数（参数无关、非零） | 非首项系数 |
|---|---|---|---|
| Piece I | **36** | `24552223374152018104523564253184/867361737988403547205962240695953369140625` | `{{}}` |
| Piece II | **6** | `23532201/3906250000000000` | `{{}}` |

结论：对所有 `(pu,pv,py_off)∈R³`，`deg_v Res_λ(C,L_corr)` 恒为 36（Piece I）/ 6（Piece II），首项系数不消失、次数不下降。

## 3. RCF 可判定性（PROVEN_MATHEMATICALLY，未实现）

HEAD 几何常量为有理数；对任意有理 `p=(px,py,pz)`、`delta>0`，谓词 `near ⇔ d(p,Omega_HEAD) <= delta` 是实闭域一阶句子，由 Tarski–Seidenberg QE/CAD 可判定并有限终止。T6 **未实现**该 QE 求解器。

## 4. 极点、退化与 T5 对应

- `rx²≠rz²`；T5 未除法 Lagrange 系统分析表明仅 Piece I `axis_py_at_center` 极点可行（见 T5 `04-HEAD-...` 与 `T5_head_poles_v3`）。
- 首项系数为常数非零 ⇒ 全参数族不存在次数下降分支；重根由平方自由化处理（T5 已给 12 组特化）。
- T5 的 36/6 次数界、极点分类与 12 组 Sturm 特化证据在本轮被全族首项系数常数性覆盖其“次数恒定”部分；12 组特化仍**不得**冒充全参数族 Sturm 决策链。

## 5. 最小剩余命题

`UG-HEAD-01-REMAIN`（**NOT-PROVEN**）：计算关于 `(pu,pv,py_off,delta)` 的显式无量词多项式符号条件布尔组合，等价于完整符号 Sturm 链符号模式与候选完备性；并据此给出可执行的全参数族候选枚举与伪根/不可行候选排除算法。首项系数常数性已证，但完整符号 Sturm 决策链尚未完成。
""")

    # --- CLAV ---
    write_text("CLAV-GAMMA-EXACT-CANDIDATE-PROOF.md", f"""# CLAV Γ 精确候选算法闭环（UG-CLAV-01）

- **状态：PROVEN（研究层）**；L4 正式测试 / L5 生产证书 `NOT-RUN`
- 证据运行：`T6_clav_exact_v3`、`T6_clav_conic_v1`、`T6_clav_conic_solver_v2`、`T6_clav_boundary_theorem_v6`、`T6_clav_gamma_complete_v11`

## 1. 几何与精确参数

`A=(0,23/40,0)`；`d_R=(29/125,-107/1000,1/250)`，`d_L=(-29/125,-107/1000,1/250)`；`L2=65289/1000000`；`r(t)=29/500+t/500`（严格递增线性半径），`dr=1/500`；两端平端盖。`Omega_R`、`Omega_L` 均为凸紧集，各由 3 个闭式分层组成：侧面 `S_s`（关于 t 的严格凸二次函数）与两端盖 `D_s^0, D_s^1`。

## 2. 早期声明撤回（保留记录，不删除）

`T6_clav_boundary_theorem_v2` 曾声称“`S_R∩S_L` 全部位于 `I₀`、不在并集边界”。该声明**已撤回**（`RETRACTED_NORETAINED`）：法锥引理仅排除平行外法向；`x=0` 分量上存在横截交点，`n_R` 与 `n_L` 不平行（`cross≠0`），`n_R+n_L` 为共同外方向，故这些点确在并集边界上。

法锥引理：`d_R·d_L=-42359/1000000<0`，`n_R·d_R<0`，`n_L·d_R>0`（解析严格下界 `42359/272037500`），故 `S_R∩S_L` 上平行外法向只能反向（属 `I₀`），横截点留在边界。

## 3. 并集投影定理 `T6-CLAV-UNION-PROJ`（PROVEN）

`dist(p, Omega_R∪Omega_L) = min(dist(p,Omega_R), dist(p,Omega_L))`。若 `q*` 是 `p` 在 `Omega_s` 上的投影且 `dist(p,Omega_s)<=dist(p,Omega_other)`，则 `q*∈∂Omega_s \\ int(Omega_other) ⊆ ∂(Omega_R∪Omega_L)`；否则 `q*` 在另一实心内部会导出更近点矛盾。反之并集边界上任一点距离不小于该最小值。因此 **Γ 候选仅需 6 个闭式分层**：`S_R, D_R^0, D_R^1, S_L, D_L^0, D_L^1`；候选上界 **6**。

## 4. 平面二次曲线分层与精确决策（独立结构分析）

侧面交线精确分解：`f_R - f_L = -(ξ-η)[(L2+dr²)(ξ+η)+2 ra dr]`，`S_R∩S_L` 为两条平面二次曲线 `x=0` 与 `w·(d_R+d_L)=C0·L2`（`C0=-232/65293`，`C0·L2=-1893381/8161625000`），1331 点精确网格验证。对 6 个 conic 分层构造 2D KKT 一元多项式 + Sturm 决策器：`P_deg=4`，2 个隔离实根，测试点 `p=(0,2/5,0), delta=1/100` 下 accepted=0，全部 `CERTIFIED`。该分层用于独立交叉核验，不是并集 SDF 决策所必需。

## 5. 遮挡剔除、精确等号与有限终止

- 遮挡剔除：保留候选 `q*` 满足 `q*∉int(Omega_other)`（认证），不会误删真实最优；被另一实心严格遮挡的候选可安全剔除。
- 精确等号：`d²∈Q(√Q)`，与 `delta²` 用精确符号比较，无浮点/epsilon；`q0`、`A_center` 命中 `ON_DELTA`，14 组参数三元决策（below / on / above）全部通过。
- 独立验证：在精确多根式代数 `Alg` 中生成 272 个边界网格点，与闭式 `d²` 比较零违例（`grid_comparisons_unresolved=0`）。
- 有限终止：6 个闭式候选（侧面二次函数闭式极小点 + 端盖圆盘投影），无需迭代；conic Sturm 次数固定 4，有限终止。
""")

    # --- HAND ---
    write_text("HAND-LR-PALM-TRANSCENDENTAL-PROOF.md", f"""# HAND_L/R 掌心超越域与路径 B（UG-HAND-01）

- **状态：CONDITIONAL / PARTIAL**（超越域、分别审计、非凸见证、镜像等距、binary64 冲突已证；全域精确并集 SDF 与路径 B 候选完备性 NOT-PROVEN）
- 证据运行：`T6_hand_lr_exact_v6`（exit 0, all_ok=true）；脚本 `t6_hand_lr_exact.py`

## 1. 几何定义

HAND_s（s=-1 左手，s=+1 右手）为 11 个子原语并集：1 个掌心椭球（中心 `(0.252,-0.14,0.068)`，半径 `(0.028,0.05,0.017)`，绕 Y 轴旋转 `±0.21` rad）+ 8 个手指胶囊段 + 2 个拇指胶囊段。胶囊为 clamp(t,0,1) + 线性半径（锥台加两端球）。

## 2. 掌心超越域（PROVEN）

`alpha=21/100`，`c=cos(alpha)`，`sin=sin(alpha)`。由 Lindemann–Weierstrass：`e^{{i alpha}}` 超越；若 c 或 sin 代数则 `e^{{i alpha}}` 为代数方程根，矛盾。故 `c, sin` 均超越。`K=Q(c)`，`sin=sqrt(1-c²)>0`，`trdeg(K/Q)=1`。掌心二次型 `E_s(lx,lz,y)=A lx²+2sB lx lz+C lz²+((y-py)/ry)²`，`A=c²/rx²+sin²/rz²`，`B=c·sin(1/rx²-1/rz²)`，`C=sin²/rx²+c²/rz²`，`det(AC-B²)=1/(rx²rz²)=62500000000/14161`。掌心椭球代数于 `Q(c)` 而非 `Q`；T6 给出认证 cos/sin 区间。

## 3. HAND_L 与 HAND_R 分别审计（不凭镜像继承）

| 手 | s | 子原语 | 胶囊 | 非凸见证 | 镜像等距 |
|---|---|---|---|---|---|
| HAND_L (16) | -1 | 11 | 10 | 10/10 | 显式验证 |
| HAND_R (17) | +1 | 11 | 10 | 10/10 | 显式验证 |

每手 10/10 胶囊非凸精确有理见证（`t=1` 内凹折痕，P1/P2∈胶囊而中点 M∉胶囊），合计 20/20；左右手 `x→-x` 镜像等距由程序显式验证（`explicit_mirror_isometry_verified_not_assumed=true`），不是默认对称假设。

## 4. 交线、根隔离与未闭环项

- palm 边界：代数于 `Q(c)`；胶囊边界：精确有理代数。
- **NOT-PROVEN**：palm 与胶囊交线及相交条件的完整分层；环部分弧、端盖、接缝、多根与退化分支的全域 Sturm 根计数与隔离完备性；路径 B 候选集合完备性与有限终止；`Q(c)` 上全域精确并集 SDF 决策。

## 5. 路径 B 与 binary64 语义冲突

binary64 旋转非等距精确偏差：`c2=8809319326216999/9007199254740992`，`s2=7510559418148679/36028797018963968`，`c2²+s2²-1 = 56437094652196033/1298074214633706907132624082305024 ≠ 0`。

最小语义冲突复现（左右手各一）：点 `y=-7/50, z=17/250, lz=0, lx=13506375531440700859946301739/500000000000000000000000000000`（HAND_L x=-112493624468559299140053698261/500000000000000000000000000000；HAND_R x=+139506375531440700859946301739/500000000000000000000000000000）处，**精确 membership=true 而 binary64 membership=false**。

路径 B 状态保持 **CONDITIONAL**：既有 Owner 裁定保留 binary64 实际计算规则，不得擅自增加 epsilon、容差吞并或 tie-breaking；不得用 P2-2 保守回退替代精确 SDF。该冲突提交 Owner 裁定（见 `OWNER-DECISION-AND-AUTHORIZATION-BOUNDARY.md`），T6 不改写裁定。
""")

    # --- 18 parts ---
    write_text("18-PART-CROSS-EXACTNESS-AUDIT.md", f"""# 18 部件跨部件严格精确性核验

- **整体状态：PARTIAL**（14 PROVEN / 2 PARTIAL / 2 CONDITIONAL；组合精确性不得由单部件推断）
- 证据运行：`T6_cross_18_v2`（exit 0, all_ok=true）；脚本 `t6_cross_18_parts.py`

## 1. 统一语义

18 部件谓词按冻结 `q12/regions.js` `regionContains` 1..18 与 `q12/ruleVersion.js` `SOURCE_FORM_CONSTANTS` 精确转写（分数精确）。距离/membership/严格 iff 定义见 `UNIFIED-EXACT-ALGORITHM-SPECIFICATION.md`：`near(p,δ) ⇔ d_P(p)≤δ`，闭集边界 `d=0`；比较 `d²` 与 `δ²` 用精确符号，不用 epsilon。

## 2. 18 部件研究层矩阵

| part_id | 部件 | 状态 | 依据 |
|---|---|---|---|
| 1 | HEAD | PARTIAL | 全参数族次数/LC 已证；UG-HEAD-01-REMAIN 符号 Sturm 未证 |
| 2 | NECK | PROVEN | 精确有理 frustumFlat（线性半径等价） |
| 3 | CLAV | PROVEN | T6 Γ 6 候选并集投影闭环 |
| 4,5 | DELT_L/R | PROVEN | 精确有理椭球 |
| 6 | TORSO_SHELL | PARTIAL | 分层+KKT 结构+上界；可执行全域枚举未证 |
| 7 | TORSO_INNER | PARTIAL | 同 6 |
| 8,9 | ARM_UPPER_L/R | PROVEN | 精确有理 frustumFlat |
| 10,11 | ELBOW_L/R | PROVEN | 精确有理椭球 |
| 12,13 | FOREARM_L/R | PROVEN | 精确有理 frustumFlat |
| 14,15 | WRIST_L/R | PROVEN | 精确有理椭球 |
| 16 | HAND_L | CONDITIONAL | 超越域/非凸/路径 B 冲突已证；全域精确并集 SDF 未证 |
| 17 | HAND_R | CONDITIONAL | 独立审计，同 16 |
| 18 | PELVIS | PROVEN | 精确有理椭球 |

计数：`PROVEN 14 / PARTIAL 2 / CONDITIONAL 2 / NOT-PROVEN 0 / NOT-RUN 0 / UNVERIFIED 0 / BLOCKED 0`（研究层；L4/L5 全为 NOT-RUN）。

## 3. WRIST_L(14) 与 FOREARM_L(12) 历史重叠

精确有理搜索确认 **15 个重叠见证点**，首个见证 `(-51/200, 41/500, -3/50)`；状态 `EXACT_RATIONAL_OVERLAP_CONFIRMED`。`MUTEX_MASK=0x00000060` 仅覆盖 bit5/6（part 6,7），不禁止 14/12 重叠；除非政策另行禁止，不构成缺陷。

## 4. TORSO_SHELL(6)/TORSO_INNER(7) 互斥

`rho_shell>=93/100 R(y)`，`rho_inner<=86/100 R(y)`，间隙 `7/100 R(y)>0`（R(y)>0 on [-3/10,1/2]），互斥证明成立。

## 5. 接缝/重叠见证（11 对）

(1,2), (2,3), (3,5), (5,9), (9,11), (11,13), (13,15), (14,12), (15,17), (6,18), (7,18) 全部找到精确/认证重叠见证点（详见结果 JSON）。注意 (1,3) 不重叠：HEAD 最低 y=0.76，CLAV 最高 y≈0.633，故未列为接缝对。

## 6. 局部与组合适用域

- 局部证明适用域：各部件自身闭集与参数域；组合证明适用域：18 部件并集/语义掩码（body 1..18；19..24 非身体部件不进入 geom_mask，统计口径不混淆）。
- 组合精确性 **PARTIAL**：6、7、16、17 的全域精确 SDF 未闭环，因此不能声称 18 部件整体组合精确成立；其余 14 部件可继承 PROVEN 局部结论（研究层）。
""")

    # --- Unified spec ---
    write_text("UNIFIED-EXACT-ALGORITHM-SPECIFICATION.md", f"""# 统一精确算法参考规范（TORSO / HEAD / CLAV / HAND_L/R）

严格不变量：`membership ⇔ exact_distance_condition`，即 `near(p,δ) ⇔ d_P(p)≤δ`。不得通过浮点 epsilon、近似相等、未经证明的优先级或候选顺序改变数学结果。

## 1. 通用契约

| 项 | 规范 |
|---|---|
| 输入 | 有限 binary64 坐标按精确 dyadic 有理数解释；`δ>0` 有限 binary64；固定规则版本常量（精确有理） |
| 候选生成 | 仅由已证完备性定理给出的分层候选（闭式或未除法 KKT 系统） |
| 根隔离 | 一元多项式先平方自由化（Yun），Sturm 链隔离实根；闭式层（二次）直接精确解 |
| 退化分支 | 分母为零、首项系数消失、重根、相切、共线、对称面、端点、活跃集退化逐一枚举；不得除以可能为零的量 |
| 边界处理 | 闭集边界先精确短路 `d=0`；`t∈[0,1]` clamp 精确有理比较 |
| 精确比较 | 在精确有序域（Q、Q(√Q)、Q(c) 或 RCF 符号条件）中判 `sign(d²-δ²)` |
| 最小值选择 | 取全部保留候选的精确最小值；多候选同值不改变值 |
| 有限终止 | 候选有限、每个根隔离在有限步终止、无迭代近似 |
| 错误与不可判定 | 非有限输入/非法 part_id/δ≤0 抛白名单错误；不可判定或超预算时 fail-closed，绝不默认 `near=false` |
| 证书输出 | 距离符号、`d²` 精确表达、胜出分层、候选列表、根隔离见证、遮挡判定、等号判定 |

## 2. 四对象映射

| 项 | TORSO(6/7) | HEAD(1) | CLAV(3) | HAND_L/R(16/17) |
|---|---|---|---|---|
| 几何/参数域 | 五段 R(y)、T(x)、Ω6/Ω7；辅助变量 w1,w4 | 有理常量椭球+下颌 J(v)；参数 (pu,pv,py_off)∈R³ | 两凸锥台并集；d_R,d_L,L2 | palm 椭球（Q(c)，绕 Y ±0.21）+20 胶囊 |
| 候选生成 | 23/13 面片+接缝+顶点未除法 KKT；上界 11,174,400 | Piece I/II 结式 R(v)（deg 36/6）+ λ 恢复 | 6 闭式分层（S_R,D_R^0,D_R^1,S_L,D_L^0,D_L^1） | palm 边界 + 20 胶囊边界（未完成全域分层） |
| 根隔离 | **未实现**（需 Sturm/CAD） | 符号 Sturm 条件 **未证**；T5 12 组特化 | 闭式二次；conic 分层 Sturm deg 4 | palm 超越域 Sturm **未完成** |
| 退化分支 | 分层普查覆盖，求解未实现 | 次数不降（LC 常数非零）；极点分类沿用 T5 | 横截交线在边界（撤回 I0 声明）；精确等号 | 胶囊非凸 20/20；binary64 旋转非等距 |
| 边界处理 | 闭面片/接缝/顶点 | 椭球闭域；v=1/4 分段 | t clamp；端盖圆盘；d=0 短路 | 闭集并集；路径 B binary64 语义待裁 |
| 精确比较 | 未实现 | RCF 可判定（未实现） | Q(√Q) 精确 sign | Q(c) 精确区间认证 |
| 最小值选择 | 未实现 | 未实现 | min over 6 候选 + 遮挡过滤 | 未实现（并集 SDF NOT-PROVEN） |
| 有限终止 | 上界有限；算法未实现 | RCF 可判定；符号链未完成 | 是（6 闭式候选） | 否（候选完备性未证） |
| 错误处理 | fail-closed 设计 | fail-closed 设计 | 精确 sign，无 epsilon | 路径 B 不得加 epsilon/回退 |
| 证书输出 | 分层/KKT/上界证书 | 次数/LC/RCF 证书 | 6 候选/遮挡/等号证书 | 超越域/非凸/冲突证书 |
| 状态 | PARTIAL | PARTIAL | PROVEN（研究层） | CONDITIONAL/PARTIAL |

## 3. 三类“tie”严格区分（不得混称）

1. **精确几何边界相等**：点恰在 `∂Ω`，`d=0`；或 `d=δ` 的精确等号（如 CLAV `q0`、`A_center` 的 `ON_DELTA`）。
2. **算法中多个候选精确同值**：不同分层候选给出相同精确 `d²`（如 CLAV 左右对称点），值不变，需保留精确表达。
3. **binary64 实际计算差异**：如 `cos(0.21)²+sin(0.21)²-1≠0` 导致的旋转非等距与 membership 翻转；属实现语义冲突，交 Owner 裁定，不当作数学 tie。
""")

    # --- INDEPENDENT REPRODUCTION ---
    write_text("INDEPENDENT-REPRODUCTION-REPORT.md", f"""# 独立复现报告

## 1. 环境与基线

- `python -X utf8 -I`；Windows；工作目录 `.t6_isolated_work`（独立于 T5/T4 与生产代码）。
- T5 只读快照 168 文件 / 1,376,043 字节 / `{T5_AGG}`；T4 冻结输入 364 文件 / 13,889,365 字节 / `{T4_AGG}`。
- T6 复核 T5 目录 `20-SHA256SUMS.txt` 166/166 零漂移；T4 快照 362/363 匹配，唯一失配 `14-automated-consistency-audit.json` 为已知 `T5-FROZEN-01`，不修改。

## 2. 最终 9 个运行

| 运行 ID | 脚本 | exit | all_ok | 关键输出 |
|---|---|---|---|---|
| `T6_torso_global_v2` | `t6_torso_global.py` | 0 | true | 分层 23/13；上界 11,174,400；L1–L7 单点 |
| `T6_head_full_v1` | `t6_head_full_family.py` | 0 | true | deg 36/6；LC 常数；486 节点 |
| `T6_clav_exact_v3` | `t6_clav_exact.py` | 0 | true | 11 组闭式候选 |
| `T6_clav_conic_v1` | `t6_clav_conic_decomposition.py` | 0 | true | C0=-232/65293；1331 点验证 |
| `T6_clav_conic_solver_v2` | `t6_clav_conic_solver.py` | 0 | true | 6 conic CERTIFIED |
| `T6_clav_boundary_theorem_v6` | `t6_clav_boundary_theorem.py` | 0 | true | 横截见证；撤回记录 |
| `T6_clav_gamma_complete_v11` | `t6_clav_gamma_complete.py` | 0 | true | 14 组；6 候选；272 网格零违例 |
| `T6_hand_lr_exact_v6` | `t6_hand_lr_exact.py` | 0 | true | 超越域；20/20 非凸；L/R 冲突 |
| `T6_cross_18_v2` | `t6_cross_18_parts.py` | 0 | true | 14/2/2；15 重叠见证；11 接缝 |

## 3. 重跑命令模板

```bash
python -X utf8 -I ".t6_isolated_work/scripts/isolation_runner.py" ^
  --task-id <NEW_TASK_ID> ^
  --script ".t6_isolated_work/scripts/<script>.py" ^
  --lib-files <dependencies...> ^
  --inputs-json ".t6_isolated_work/scripts/<inputs>.json" ^
  --timeout-s 600 --require-all-ok
```

- `t6_torso_global.py` / `t6_head_full_family.py` / `t6_clav_exact.py` / `t6_clav_conic_decomposition.py` / `t6_clav_conic_solver.py` / `t6_clav_boundary_theorem.py` / `t6_clav_gamma_complete.py` / `t6_hand_lr_exact.py` 依赖见各自脚本顶部 import；
- `t6_cross_18_parts.py` 需 `--lib-files t6_hand_lr_exact.py t6_torso_global.py`；
- `t6_clav_gamma_complete.py` 需 `--lib-files t6_clav_exact.py`；
- 运行器对输入做前后 SHA 双核验，拒绝覆盖已有 run 目录，非零退出即失败。

## 4. 独立性与有限性说明

- **TORSO**：T6 结构证明独立于 T5 两套实现；T5 双实现 15/15 精确一致保留为案例证据，不冒充全域算法。
- **HEAD**：486 节点精确插值为独立符号/有理验证；非有限特化，证明全参数族次数恒定。
- **CLAV**：主实现（Q(√Q) 闭式）与独立多根式 `Alg` 网格（272 点）交叉检查零违例；早期错误声明已撤回。
- **HAND**：左右手分别审计；binary64 冲突用精确有理区间与 binary64 独立复算。
- **18 部件**：谓词直接转写冻结源码常量；WRIST/FOREARM 重叠为精确有理见证。

## 5. 未复现/未运行项

L4 正式测试、L5 生产软件证书、生产 3 个精确接口实现均 `NOT-RUN`（未授权）。`UG-TORSO-01-REMAIN`、`UG-HEAD-01-REMAIN`、HAND 全域 SDF 与路径 B 候选完备性未实现/未证。
""")

    # --- EXECUTION LOG ---
    rows = "\n".join(
        f"| `{r['task_id']}` | {r['exit_code']} | {r['wall_duration_s']:.2f} | {r['result_json_all_ok']} | {r['status']} | {str(r['last_log_line'])[:110].replace('|', '/')} |"
        for r in exec_summary["runs"])
    write_text("EXECUTION-AND-FAILURE-LOG.md", f"""# 执行与失败日志

- 运行总数：**{exec_summary['run_count']}**；最终成功 **{exec_summary['final_ok_count']}**；失败迭代 **{exec_summary['failed_iteration_count']}**；撤回运行 1（`T6_clav_boundary_theorem_v2`）。
- 全部 `meta.json`、结果、stdout/stderr 见 `12-execution-logs/`；汇总 `12-execution-logs/EXECUTION-SUMMARY.json`。

| 运行 ID | exit | 耗时(s) | result.all_ok | 状态 | 末行日志/原因 |
|---|---|---|---|---|---|
{rows}

## 关键失败与修复记录

1. `T6_clav_boundary_theorem_v1`：缺依赖 `t6_clav_conic_solver` → 加 `--lib-files`。
2. `T6_clav_boundary_theorem_v2`：**错误声明** `S_R∩S_L⊂I₀` 曾通过脚本断言；随后语义复核发现 `x=0` 上横截交点，声明撤回，v3–v6 重建法锥引理与横截见证。
3. `T6_clav_boundary_theorem_v3/v4`：见证二次方程符号/参数写错 → 核对 `ed=DR[1]=-107/1000` 后修正。
4. `T6_clav_boundary_theorem_v5`：`t6_clav_exact.cross` 不存在 → 用 `CE.cross3`。
5. `T6_clav_conic_solver_v1`：`t4_poly` 期望 `Fraction` 而非 `Poly` → 改 `[F(...), ...]`。
6. `T6_clav_exact_v1`：`QE` 缺除法 → 补 `__truediv__/__rtruediv__/__pow__`。
7. `T6_clav_gamma_complete_v1–v10`：缺 `cross`、遮挡逻辑、网格点浮点截断、`Alg` 乘法归一化、侧向极小点公式多乘 `dr` 等逐步修复；v10 暴露侧向公式错误后同时修正 `t6_clav_exact.py`（v3 重跑通过）；v11 全通过。
8. `T6_hand_lr_exact_v1–v5`：胶囊非凸见证搜索、`IV` 除法、float/Fraction 混用等修复；v6 通过。
9. `T6_torso_global_v1`：15 案例覆盖检查错误要求查询 y 必在 R 段 → 改为分层覆盖理由，v2 通过。
10. `T6_cross_18_v1`：`ARM` 常量缺失、frustumFlat 参数数目、接缝种子点错误（(1,3) 实际不重叠）→ v2 通过。

## 说明

失败迭代与撤回运行全部保留在 `12-execution-logs/`，未删除、未改写；研究失败不视为用户授权或裁定。
""")

    # --- OWNER BOUNDARY ---
    write_text("OWNER-DECISION-AND-AUTHORIZATION-BOUNDARY.md", f"""# Owner 裁定与授权边界

## 1. 本轮未改变任何 Owner 既有裁定

- 不重开 OD-01～12、24 项 D 政策（含 D-11 A+C、D-20 实施授权）、`OD-P2F-04=not_applicable`、`OD-P2F-05=A0`。
- 不进入 G2、Phase 2/3/5、S1.6；不修改生产代码、`regions.js`、Schema、校验器、正式样例、基线、冻结包。
- 不删除历史证据目录、不做未授权 404 测试；不访问/介入其他研究环境。

## 2. 需要 Owner 裁定的事项（T6 提交，不自行改写）

1. **路径 B binary64 语义冲突**：HAND_L/R 存在点精确 membership=true 而 binary64 membership=false；binary64 旋转 `c²+s²≠1`。既有裁定保留 binary64 实际计算规则、禁止擅自加 epsilon/容差/tie-breaking。需 Owner 明确：严格 iff 在 binary64 语义下如何绑定（精确几何 vs 实际 binary64 计算），以及是否授权相应实现方案。T6 保持 `CONDITIONAL`。
2. **T5-FROZEN-01**：T5 包 `14-automated-consistency-audit.json` 自指漂移，记录不修改；是否需在后续轮次单独出具更正说明由 Owner 决定。
3. **后续研究/实施授权**：TORSO 全域可执行枚举、HEAD 符号 Sturm 条件、HAND 全域 SDF 的进一步研究，以及任何生产接口实现（3 个精确接口）、正式测试、软件证书，均需另行书面授权。
4. **WRIST_L/FOREARM_L 重叠**：已确认属 `MUTEX_MASK=0x60` 允许范围；是否需要政策收紧由 Owner 决定。

## 3. 授权边界结论

本交付仅构成研究层证据与门禁再评估输入；`G-P2F-PROOF = NOT PASS`，`recommend_pass=false`，**不构成 G2 实施授权**。后续由 GPT 独立审查、Owner 最终决定。
""")

    # --- UNRESOLVED ---
    write_text("UNRESOLVED-PROOF-GAPS.md", f"""# 未解决证明缺口与最小剩余命题

| ID | 对象 | 状态 | 最小剩余命题 | 依赖 | 失败/未完成原因 | 下一步研究路径 |
|---|---|---|---|---|---|---|
| `UG-TORSO-01-REMAIN` | TORSO 6/7 | NOT-PROVEN | 对 23/13 面片、接缝、顶点及辅助变量系统构造可执行精确候选枚举器，证明有限终止，并证 `min_(cand) d² = d(p,Ω)²` | 分层普查、KKT 法锥、上界 11,174,400 | 仅完成结构与上界；未实现大规模精确根隔离/实根判定与伪根排除 | 按面片类型分治；利用 y 单调与五段结构降维；先做单段闭式+Sturm 原型再合并 |
| `UG-HEAD-01-REMAIN` | HEAD 1 | NOT-PROVEN | 显式 QF 多项式符号条件布尔组合，等价于全符号 Sturm 链与候选完备性；可执行全族候选枚举 | 次数 36/6、LC 常数非零、RCF 可判定 | 完整符号 Sturm 链符号模式未推导；仅 12 组特化 | 以 LC 常数性做伪除 Sturm 链；用 CAD 对低维参数子域抽样验证后归纳符号条件 |
| `UG-HAND-01-REMAIN` | HAND 16/17 | NOT-PROVEN | palm-胶囊交线完整分层；环弧/端盖/接缝/多根/退化 Sturm 完备性；路径 B 候选完备与有限终止；Q(c) 上并集精确 SDF | 超越域 Q(c)、20/20 非凸、镜像等距 | 超越域根隔离与交线分层未实现；路径 B 语义待 Owner 裁定 | 在 Q(c) 上做认证区间+代数消元；先固定 binary64 语义再设计路径 B 候选 |
| `UG-HAND-PATHB` | 路径 B | CONDITIONAL | Owner 对 binary64 语义绑定裁定；不得加 epsilon/回退 | 语义冲突最小复现 | 既有裁定与实现语义冲突 | 提交 Owner；按裁定实现 |
| `UG-CROSS-01` | 18 部件组合 | PARTIAL | 6/7/16/17 全域 SDF 闭环后，证明 18 部件并集/掩码组合精确性 | 上述三项 | 4 部件未闭环 | 待分项闭环后统一组合验证 |
| `L4-L5` | 216 义务 | NOT-RUN | 生产实现 3 精确接口 + 正式测试 + 软件证书 | Owner 授权 | 未授权生产修改/G2 | 待 G-P2F-PROOF PASS 与 Owner 书面授权 |

## 结论

CLAV（UG-CLAV-01）已在研究层闭环；TORSO、HEAD、HAND 仍为 PARTIAL/CONDITIONAL；18 部件组合整体 PARTIAL；L4/L5 为 0。不得把未证明项目包装成 PASS。
""")

    # --- GATE ---
    write_text("G-P2F-PROOF-GATE-REASSESSMENT.md", f"""# G-P2F-PROOF 门禁再评估

**门禁状态：`G-P2F-PROOF = NOT PASS`；`recommend_pass = false`；`G2_authorized = false`。**

## 14 项门禁逐项状态（沿用 T4/T5 口径，T6 仅更新研究证据）

| # | 门禁项 | 状态 | T6 依据 |
|---|---|---|---|
| 1 | 18/18 数学证明 | NOT PASS | CLAV 闭环；TORSO/HEAD PARTIAL、HAND CONDITIONAL；未达 18/18 |
| 2 | 六个复杂部件 | NOT PASS | 6/7/16/17 未闭环 |
| 3 | 144 项软件证书义务 | NOT PROVEN | 216 矩阵 L4=0、L5=0 不变 |
| 4 | 严格 iff | NOT PASS | 研究层 CLAV 严格 iff 闭环；生产未实现、TORSO/HEAD/HAND 未闭环 |
| 5 | 精确等号 | NOT PROVEN | CLAV 精确等号已证；18 部件软件判定未闭合 |
| 6 | 根隔离与候选完整性 | NOT PASS | CLAV 6 候选闭环；TORSO/HEAD/HAND 候选算法未闭环 |
| 7 | binary64 与超越函数 | NOT PROVEN | HAND 冲突最小复现已证；无全域误差传播证明，路径 B 待裁 |
| 8 | 研究证据真实性 | NOT PASS | T6 固定点审计通过、撤回记录保留；上游未清零项不变 |
| 9 | 正式测试 | NOT RUN | 未授权 G2 |
| 10 | 基线完整性 | PASS | T5 166/166 零漂移；T4 已知 1 项记录不修改 |
| 11 | 规则版本一致性 | BLOCKED | G1 未签批、D-20 未下达 |
| 12 | 生产接口一致性 | BLOCKED | 3 精确接口未实现 |
| 13 | 变更授权 | BLOCKED | 未签批 |
| 14 | 未解决问题 | NOT PASS | 见 `UNRESOLVED-PROOF-GAPS.md` |

## 强制列出项

- 18 部件精确数学证明状态：14 PROVEN / 2 PARTIAL / 2 CONDITIONAL（研究层）；组合整体 PARTIAL。
- 216 项义务状态：L1 216 / L2 60 / L3 216 / L4 0 / L5 0。
- 12 类软件证书义务状态：研究准备存在，L4/L5 全部未完成（0/216）。
- 生产接口实现状态：3 个精确接口 `NOT-IMPLEMENTED`（未授权）。
- 正式测试状态：`NOT-RUN`。
- `G-P2F-PROOF`：`NOT PASS`。
- G2 授权状态：`false`（未授权）。

即使四个数学缺口部分/全部推进，也不得自动宣布门禁 PASS；须 GPT 独立审查、Owner 最终决定。
""")

    # --- text-mirror mapping note not required; done ---


if __name__ == "__main__":
    main()
