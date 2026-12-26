# -*- coding: utf-8 -*-
"""Audit 05: independent reproduction of final T6 scripts from the public snapshot only."""
import datetime, hashlib, json, os, re, shutil, subprocess, sys

AUD = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis\deliver\v035\s151\Q12-GLM-T6-INDEPENDENT-PROOF-AND-DELIVERY-AUDIT-06"
ROOT = os.path.join(AUD, "audit-input", "t6-public-snapshot")
SRC = os.path.join(ROOT, "11-research-scripts-and-oracles")
REPRO = os.path.join(AUD, "audit-repro")
RUNS = os.path.join(AUD, "audit-runs", "repro")
PATCH_TOKEN = "NOT_AVAILABLE_IN_T6_PUBLIC_SNAPSHOT"

JOBS = [
    ("t6_torso_global.py", "T6_torso_global_v2", []),
    ("t6_clav_exact.py", "T6_clav_exact_v3", []),
    ("t6_clav_conic_decomposition.py", "T6_clav_conic_v1", []),
    ("t6_clav_gamma_complete.py", "T6_clav_gamma_complete_v11", ["t6_clav_exact.py"]),
    ("t6_hand_lr_exact.py", "T6_hand_lr_exact_v6", []),
    ("t6_cross_18_parts.py", "T6_cross_18_v2", ["t6_hand_lr_exact.py", "t6_torso_global.py"]),
]
BLOCKED = [
    ("t6_head_full_family.py", "T6_head_full_v1", "imports t4_poly (not included in T6 public snapshot); reads T4 frozen out-result logs not included in snapshot"),
    ("t6_clav_conic_solver.py", "T6_clav_conic_solver_v2", "imports t4_poly (not included in T6 public snapshot)"),
    ("t6_clav_boundary_theorem.py", "T6_clav_boundary_theorem_v6", "imports t6_clav_conic_solver -> t4_poly (not included in T6 public snapshot)"),
]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def patch(src):
    s = open(src, encoding="utf-8").read()
    s = re.sub(r'sha\(os\.path\.join\(Q12, "regions\.js"\)\)', '"%s"' % PATCH_TOKEN, s)
    s = re.sub(r'sha\(os\.path\.join\(Q12, "ruleVersion\.js"\)\)', '"%s"' % PATCH_TOKEN, s)
    s = re.sub(r'sha\(os\.path\.join\(T4F, "11-research-scripts-and-oracles", "torso_knot_tie_exact\.py"\)\)', '"%s"' % PATCH_TOKEN, s)
    return s


def strip(obj):
    if isinstance(obj, dict):
        return {k: strip(v) for k, v in obj.items() if k not in ("frozen_inputs_sha256",)}
    if isinstance(obj, list):
        return [strip(x) for x in obj]
    return obj


def main():
    os.makedirs(REPRO, exist_ok=True)
    os.makedirs(RUNS, exist_ok=True)
    # copy all scripts (patched) + inputs into audit-repro
    for fn in sorted(os.listdir(SRC)):
        if fn.endswith(".py"):
            open(os.path.join(REPRO, fn), "w", encoding="utf-8", newline="\n").write(patch(os.path.join(SRC, fn)))
        else:
            shutil.copyfile(os.path.join(SRC, fn), os.path.join(REPRO, fn))
    logs = []
    for script, tid, libs in JOBS:
        outdir = os.path.join(RUNS, tid)
        os.makedirs(outdir, exist_ok=True)
        env = dict(os.environ)
        env["T6_TASK_OUT"] = outdir
        env["T5_TASK_OUT"] = outdir
        env["T4_TASK_OUT"] = outdir
        cmd = [sys.executable, "-X", "utf8", "-I", os.path.join(REPRO, script)]
        t0 = datetime.datetime.now(datetime.timezone.utc).isoformat()
        p = subprocess.run(cmd, cwd=REPRO, env=env, capture_output=True, text=True, timeout=600)
        rp = os.path.join(outdir, "result.json")
        repro = json.load(open(rp, encoding="utf-8")) if os.path.isfile(rp) else None
        pubp = os.path.join(ROOT, "12-execution-logs", tid, "out__result.json")
        pub = json.load(open(pubp, encoding="utf-8"))
        match = repro is not None and strip(repro) == strip(pub)
        diff_keys = []
        if repro is not None and not match:
            a, b = strip(repro), strip(pub)
            for k in sorted(set(a) | set(b)):
                if a.get(k) != b.get(k):
                    diff_keys.append(k)
        logs.append({
            "script": script, "published_run": tid, "command": cmd, "cwd": REPRO,
            "script_sha256_in_snapshot": sha(os.path.join(SRC, script)),
            "patched_script_sha256": sha(os.path.join(REPRO, script)),
            "patch_note": "only Q12/T4F external file-hash lookups replaced by placeholder; computation unchanged",
            "exit_code": p.returncode, "stdout": p.stdout.strip()[:500], "stderr": p.stderr.strip()[-800:],
            "result_json_sha256": sha(rp) if os.path.isfile(rp) else None,
            "published_result_sha256": sha(pubp),
            "match_published_excluding_external_hash_fields": match,
            "diff_keys": diff_keys, "start_utc": t0,
            "published_all_ok": pub.get("all_ok"),
            "repro_all_ok": repro.get("all_ok") if repro else None,
        })
    blocked = [{"script": s, "published_run": t, "reason": r, "reproducible": False} for s, t, r in BLOCKED]
    out = {"schema": "q12-glm-t6-reproduction-log/v1",
           "reproduced_count": sum(1 for x in logs if x["match_published_excluding_external_hash_fields"]),
           "attempted_count": len(logs), "blocked_count": len(blocked),
           "reproduced": logs, "blocked": blocked,
           "all_ok": all(x["match_published_excluding_external_hash_fields"] for x in logs)}
    with open(os.path.join(AUD, "audit-runs", "repro-log.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(json.dumps({"reproduced_count": out["reproduced_count"], "attempted": len(logs), "blocked": len(blocked),
                      "rows": [(x["script"], x["exit_code"], x["match_published_excluding_external_hash_fields"], x["diff_keys"], x["stderr"][-120:]) for x in logs]},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
