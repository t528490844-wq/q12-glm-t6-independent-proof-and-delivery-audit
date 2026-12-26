# -*- coding: utf-8 -*-
"""Audit 07: read-only independent verification of T5/T4 frozen baselines.

Verifies (read-only; no file in T5/T4 is modified):
  - T5 package: 168 files, 1,376,043 bytes, aggregate sha256 71f1f911...
  - T5 20-SHA256SUMS.txt: 166 lines, each checked against on-disk bytes
  - T4 package: 364 files, 13,889,365 bytes, aggregate sha256 2cf122d1...
  - T4 20-SHA256SUMS.txt: 363 lines, each checked against on-disk bytes
  - T5-FROZEN-01 preserved: 14-automated-consistency-audit.json drift
"""
import csv, hashlib, json, os

AUD = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis\deliver\v035\s151\Q12-GLM-T6-INDEPENDENT-PROOF-AND-DELIVERY-AUDIT-06"
T5 = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis\deliver\v035\s151\Q12-P2.1-Fourth-Round-Evidence-Verification-And-Proof-Closure"
T4 = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis\deliver\v035\s151\Q12-P2.1-Fourth-Round-Proof-Closure"
SNAP = os.path.join(AUD, "audit-input", "t6-public-snapshot")
EXP_T5_AGG = "71f1f91190fb13d0ce5cc331aba206f48e533d4e01a38ced546ff12f02ad69e0"
EXP_T4_AGG = "2cf122d1845f80492ddaa031c4552db7d5576cbd3b46a0fde27636380ec5262d"


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def scan(root):
    files = []
    for r, ds, fs in os.walk(root):
        rel_r = os.path.relpath(r, root).replace("\\", "/")
        for f in fs:
            rel = f if rel_r == "." else rel_r + "/" + f
            p = os.path.join(root, rel)
            files.append({"path": rel, "bytes": os.path.getsize(p), "sha256": sha256(p)})
    files.sort(key=lambda x: x["path"])
    total = sum(e["bytes"] for e in files)
    agg = hashlib.sha256(("\n".join(f"{e['sha256']}  {e['path']}" for e in files)).encode("utf-8")).hexdigest()
    return files, total, agg


def check_sums(root, files, sums_name):
    sums_path = os.path.join(root, sums_name)
    lines = [l.strip() for l in open(sums_path, encoding="utf-8") if l.strip()]
    sums = {}
    for l in lines:
        h, p = l.split("  ", 1)
        sums[p] = h
    fmap = {e["path"]: e for e in files}
    rows = []
    mismatches = []
    for p, h in sums.items():
        actual = fmap.get(p, {}).get("sha256")
        ok = actual == h
        rows.append({"path": p, "listed_sha256": h, "actual_sha256": actual,
                     "bytes": fmap.get(p, {}).get("bytes"), "match": ok})
        if not ok:
            mismatches.append({"path": p, "listed": h, "actual": actual})
    unlisted = sorted(set(fmap) - set(sums))
    return {"sums_line_count": len(lines), "rows": rows, "mismatches": mismatches,
            "unlisted_files": unlisted}


def main():
    t5_files, t5_total, t5_agg = scan(T5)
    t4_files, t4_total, t4_agg = scan(T4)
    t5s = check_sums(T5, t5_files, "20-SHA256SUMS.txt")
    t4s = check_sums(T4, t4_files, "20-SHA256SUMS.txt")

    t5_man = json.load(open(os.path.join(T5, "19-manifest.json"), encoding="utf-8"))
    t4_man = json.load(open(os.path.join(T4, "19-manifest.json"), encoding="utf-8"))
    snap_baseline = json.load(open(os.path.join(SNAP, "01-frozen-baseline", "baseline-recheck.json"), encoding="utf-8"))

    res = {
        "schema": "glm-t6-audit-baseline/v1",
        "t5": {
            "dir": T5, "file_count": len(t5_files), "total_bytes": t5_total,
            "aggregate_sha256": t5_agg,
            "expected_file_count": 168, "expected_total_bytes": 1376043, "expected_aggregate": EXP_T5_AGG,
            "count_ok": len(t5_files) == 168, "bytes_ok": t5_total == 1376043,
            "aggregate_ok": t5_agg == EXP_T5_AGG,
            "sums_line_count": t5s["sums_line_count"],
            "sums_mismatch_count": len(t5s["mismatches"]),
            "sums_mismatches": t5s["mismatches"],
            "unlisted_files": t5s["unlisted_files"],
            "manifest_file_count": t5_man.get("file_count_excluding_two_manifests"),
            "manifest_total_bytes": t5_man.get("total_bytes_excluding_two_manifests"),
            "manifest_says_t4_file_count": t5_man.get("frozen_input_file_count"),
            "manifest_says_t4_total_bytes": t5_man.get("frozen_input_total_bytes"),
            "manifest_says_t4_aggregate": t5_man.get("frozen_input_aggregate_sha256"),
            "manifest_finding": t5_man.get("frozen_integrity_finding"),
            "gate_conclusion": t5_man.get("gate_conclusion"),
        },
        "t4": {
            "dir": T4, "file_count": len(t4_files), "total_bytes": t4_total,
            "aggregate_sha256": t4_agg,
            "expected_file_count": 364, "expected_total_bytes": 13889365, "expected_aggregate": EXP_T4_AGG,
            "count_ok": len(t4_files) == 364, "bytes_ok": t4_total == 13889365,
            "aggregate_ok": t4_agg == EXP_T4_AGG,
            "sums_line_count": t4s["sums_line_count"],
            "sums_mismatch_count": len(t4s["mismatches"]),
            "sums_mismatches": t4s["mismatches"],
            "unlisted_files": t4s["unlisted_files"],
            "manifest_file_count": t4_man.get("file_count_excluding_two_manifests"),
            "t5_frozen_01_preserved": (
                len(t4s["mismatches"]) == 1
                and t4s["mismatches"][0]["path"] == "14-automated-consistency-audit.json"
                and t4s["mismatches"][0]["listed"] == "02b11e6be21429cb8af2c428b1ab7b9bd621e152a1778ced1159b3b268b97bf3"
                and t4s["mismatches"][0]["actual"] == "1ce622d8a27b3d9ff23a5b2a7c2c8d833a6360af941634c2f2091ee2505e1532"
            ),
        },
        "t6_self_reported_baseline": {
            "t5_file_count": snap_baseline.get("t5_file_count"),
            "t5_total_bytes": snap_baseline.get("t5_total_bytes"),
            "t5_aggregate": snap_baseline.get("t5_aggregate_sha256_from_t6_baseline"),
            "t4_aggregate": snap_baseline.get("t4_frozen_aggregate_sha256"),
            "t4_snapshot_sha256sums_lines": snap_baseline.get("t4_snapshot_sha256sums_lines"),
            "t4_snapshot_mismatches": snap_baseline.get("t4_snapshot_mismatches"),
            "t4_known_defect": snap_baseline.get("t4_known_defect"),
            "t5_sha256sums_lines": snap_baseline.get("t5_sha256sums_lines"),
            "t5_sha256sums_mismatches": snap_baseline.get("t5_sha256sums_mismatches"),
            "t6_claim_matches_independent": (
                snap_baseline.get("t5_file_count") == len(t5_files)
                and snap_baseline.get("t5_total_bytes") == t5_total
                and snap_baseline.get("t5_aggregate_sha256_from_t6_baseline") == t5_agg
                and snap_baseline.get("t4_frozen_aggregate_sha256") == t4_agg
                and snap_baseline.get("t4_snapshot_sha256sums_lines") == t4s["sums_line_count"]
                and snap_baseline.get("t5_sha256sums_lines") == t5s["sums_line_count"]
            ),
        },
        "all_ok": (
            len(t5_files) == 168 and t5_total == 1376043 and t5_agg == EXP_T5_AGG
            and len(t4_files) == 364 and t4_total == 13889365 and t4_agg == EXP_T4_AGG
            and len(t5s["mismatches"]) == 0 and t5s["sums_line_count"] == 166
            and len(t4s["mismatches"]) == 1 and t4s["sums_line_count"] == 363
        ),
    }
    with open(os.path.join(AUD, "audit-runs", "baseline-audit.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    with open(os.path.join(AUD, "17-T5-166-ITEM-HASH-RECHECK.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["path", "bytes", "listed_sha256", "actual_sha256", "match"])
        for r in t5s["rows"]:
            w.writerow([r["path"], r["bytes"], r["listed_sha256"], r["actual_sha256"], "OK" if r["match"] else "MISMATCH"])
    print(json.dumps({
        "t5": {k: res["t5"][k] for k in ["file_count", "total_bytes", "aggregate_sha256", "aggregate_ok", "sums_line_count", "sums_mismatch_count", "unlisted_files"]},
        "t4": {k: res["t4"][k] for k in ["file_count", "total_bytes", "aggregate_sha256", "aggregate_ok", "sums_line_count", "sums_mismatch_count", "unlisted_files", "t5_frozen_01_preserved"]},
        "t6_claim_matches_independent": res["t6_self_reported_baseline"]["t6_claim_matches_independent"],
        "all_ok": res["all_ok"],
    }, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
