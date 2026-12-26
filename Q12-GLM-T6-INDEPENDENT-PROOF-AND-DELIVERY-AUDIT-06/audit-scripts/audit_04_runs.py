# -*- coding: utf-8 -*-
"""Audit 04: 35-run log integrity + final-9 recheck from public snapshot."""
import csv, json, os

AUD = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis\deliver\v035\s151\Q12-GLM-T6-INDEPENDENT-PROOF-AND-DELIVERY-AUDIT-06"
ROOT = os.path.join(AUD, "audit-input", "t6-public-snapshot")
LOGS = os.path.join(ROOT, "12-execution-logs")
FINAL = ["T6_torso_global_v2", "T6_head_full_v1", "T6_clav_exact_v3", "T6_clav_conic_v1",
         "T6_clav_conic_solver_v2", "T6_clav_boundary_theorem_v6", "T6_clav_gamma_complete_v11",
         "T6_hand_lr_exact_v6", "T6_cross_18_v2"]
SCRIPTS = ["t6_torso_global.py", "t6_head_full_family.py", "t6_clav_exact.py",
           "t6_clav_conic_decomposition.py", "t6_clav_conic_solver.py", "t6_clav_boundary_theorem.py",
           "t6_clav_gamma_complete.py", "t6_hand_lr_exact.py", "t6_cross_18_parts.py"]


def main():
    summ = json.load(open(os.path.join(LOGS, "EXECUTION-SUMMARY.json"), encoding="utf-8"))
    by = {r["task_id"]: r for r in summ["runs"]}
    rows = []
    mismatches = []
    for r in summ["runs"]:
        tid = r["task_id"]
        d = os.path.join(LOGS, tid)
        files = sorted(os.listdir(d)) if os.path.isdir(d) else []
        meta = None
        meta_ok = False
        if "meta.json" in files:
            try:
                meta = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8"))
                meta_ok = True
            except Exception:
                meta_ok = False
        res_ok = None
        res_present = "out__result.json" in files
        if res_present:
            try:
                rj = json.load(open(os.path.join(d, "out__result.json"), encoding="utf-8"))
                res_ok = rj.get("all_ok")
            except Exception:
                res_ok = "BAD_JSON"
        meta_exit = meta.get("exit_code") if meta else None
        meta_allok = meta.get("runner_all_ok") if meta else None
        meta_cmd = meta.get("command") if meta else None
        consistent = (meta_ok and meta_exit == r["exit_code"]
                      and (r["runner_all_ok"] is None or meta_allok == r["runner_all_ok"])
                      and res_ok == r["result_json_all_ok"])
        if not consistent:
            mismatches.append(tid)
        rows.append({
            "task_id": tid, "status": r["status"], "summary_exit_code": r["exit_code"],
            "meta_exit_code": meta_exit, "summary_all_ok": r["runner_all_ok"],
            "meta_all_ok": meta_allok, "result_json_present": res_present,
            "result_json_all_ok": res_ok, "timed_out": r["timed_out"],
            "wall_duration_s": r["wall_duration_s"], "dir_file_count": len(files),
            "has_meta": "meta.json" in files, "has_stdout": "logs__stdout.log" in files,
            "has_stderr": "logs__stderr.log" in files,
            "meta_command": (meta_cmd if isinstance(meta_cmd, str) else json.dumps(meta_cmd))[:220] if meta_cmd else "",
            "consistent": consistent,
        })
    final_checks = []
    for tid in FINAL:
        d = os.path.join(LOGS, tid)
        meta = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8"))
        rj = json.load(open(os.path.join(d, "out__result.json"), encoding="utf-8"))
        pre_ok = all(x.get("ok_pre") is True for x in meta.get("inputs_pre", []))
        post_ok = all(x.get("unchanged_after_run") is True for x in meta.get("inputs_post", []))
        cmd = meta.get("command", [])
        final_checks.append({
            "task_id": tid, "exit_code": meta.get("exit_code"), "runner_all_ok": meta.get("runner_all_ok"),
            "result_json_all_ok": rj.get("all_ok"), "timed_out": meta.get("timed_out"),
            "uses_utf8_I": ("-X" in cmd and "utf8" in cmd and "-I" in cmd),
            "inputs_pre_ok": pre_ok, "inputs_post_ok": post_ok,
            "input_count": len(meta.get("inputs_pre", [])),
            "script_sha256": meta.get("private_script_sha256") or meta.get("script_sha256"),
            "stdout_bytes": os.path.getsize(os.path.join(d, "logs__stdout.log")),
            "stderr_bytes": os.path.getsize(os.path.join(d, "logs__stderr.log")),
        })
    scripts_present = {s: os.path.isfile(os.path.join(ROOT, "11-research-scripts-and-oracles", s)) for s in SCRIPTS}
    runner_present = os.path.isfile(os.path.join(ROOT, "11-research-scripts-and-oracles", "isolation_runner.py"))
    out = {
        "schema": "q12-glm-t6-runlog-audit/v1",
        "run_count_summary": len(summ["runs"]),
        "summary_declared_run_count": summ.get("run_count"),
        "readme_claimed_run_count": 35,
        "run_dirs": len([x for x in os.listdir(LOGS) if os.path.isdir(os.path.join(LOGS, x))]),
        "final_runs_claimed": FINAL,
        "retracted_runs": summ.get("retracted_runs"),
        "status_distribution": {k: sum(1 for r in summ["runs"] if r["status"] == k)
                                for k in sorted(set(r["status"] for r in summ["runs"]))},
        "inconsistent_runs": mismatches,
        "final_checks": final_checks,
        "all_final_ok": all(c["exit_code"] == 0 and c["runner_all_ok"] is True and c["result_json_all_ok"] is True
                            and c["uses_utf8_I"] and c["inputs_pre_ok"] and c["inputs_post_ok"] for c in final_checks),
        "scripts_present": scripts_present,
        "runner_present": runner_present,
        "all_ok": (len(summ["runs"]) == 34 and summ.get("run_count") == 34 and not mismatches and all(scripts_present.values()) and runner_present
                   and all(c["exit_code"] == 0 and c["runner_all_ok"] is True and c["result_json_all_ok"] is True
                           and c["uses_utf8_I"] and c["inputs_pre_ok"] and c["inputs_post_ok"] for c in final_checks)),
        "rows": rows,
    }
    with open(os.path.join(AUD, "audit-runs", "runlog-audit.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    with open(os.path.join(AUD, "13-35-RUN-LOG-INTEGRITY-AUDIT.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
