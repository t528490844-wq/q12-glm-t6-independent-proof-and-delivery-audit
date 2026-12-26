# -*- coding: utf-8 -*-
"""Audit 01: independent integrity audit of the public T6 snapshot (read-only)."""
import csv, hashlib, json, os

AUD = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis\deliver\v035\s151\Q12-GLM-T6-INDEPENDENT-PROOF-AND-DELIVERY-AUDIT-06"
ROOT = os.path.join(AUD, "audit-input", "t6-public-snapshot")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main():
    manifest = json.load(open(os.path.join(ROOT, "manifest.json"), encoding="utf-8"))
    sums = {}
    dup_sums = []
    for l in open(os.path.join(ROOT, "SHA256SUMS.txt"), encoding="utf-8").read().splitlines():
        h, p = l.split("  ", 1)
        if p in sums:
            dup_sums.append(p)
        sums[p] = h
    files = {}
    for r, _, fs in os.walk(ROOT):
        for f in fs:
            p = os.path.join(r, f)
            rel = os.path.relpath(p, ROOT).replace("\\", "/")
            files[rel] = {"bytes": os.path.getsize(p), "sha256": sha(p)}
    man = manifest["files"]
    rows = []
    issues = []
    for rel in sorted(set(files) | set(man) | set(sums)):
        a = files.get(rel)
        m = man.get(rel)
        s = sums.get(rel)
        if a is None:
            status = "MISSING_ON_DISK"
            issues.append({"path": rel, "issue": "missing_on_disk", "detail": "in manifest/sums but file absent"})
        elif rel in ("manifest.json", "SHA256SUMS.txt"):
            status = "SELF_REFERENTIAL_LISTED_IN_SUMS" if s else "SELF_REFERENTIAL_EXCLUDED_FROM_MANIFEST"
        elif m is None:
            status = "EXTRA_NOT_IN_MANIFEST"
            issues.append({"path": rel, "issue": "extra_not_in_manifest", "detail": "on disk not in manifest"})
        elif m["sha256"] != a["sha256"] or m["bytes"] != a["bytes"]:
            status = "MANIFEST_MISMATCH"
            issues.append({"path": rel, "issue": "manifest_mismatch",
                           "detail": "disk=%s/%d manifest=%s/%d" % (a["sha256"], a["bytes"], m["sha256"], m["bytes"])})
        elif s is None:
            status = "MISSING_IN_SHA256SUMS"
            issues.append({"path": rel, "issue": "missing_in_sha256sums", "detail": "not listed in SHA256SUMS.txt"})
        elif s != a["sha256"]:
            status = "SHA256SUMS_MISMATCH"
            issues.append({"path": rel, "issue": "sha256sums_mismatch",
                           "detail": "disk=%s sums=%s" % (a["sha256"], s)})
        else:
            status = "OK"
        rows.append({"path": rel, "in_manifest": rel in man, "in_sha256sums": rel in sums,
                     "actual_bytes": a["bytes"] if a else 0, "manifest_bytes": m["bytes"] if m else "",
                     "actual_sha256": a["sha256"] if a else "",
                     "manifest_sha256": m["sha256"] if m else "",
                     "sha256sums_sha256": s or "", "status": status})
    benign_empty = 0
    for rel, a in sorted(files.items()):
        if a["bytes"] == 0:
            if rel.startswith("12-execution-logs/") and rel.endswith(("logs__stdout.log", "logs__stderr.log")):
                benign_empty += 1
                issues.append({"path": rel, "issue": "empty_log_stream_benign",
                               "detail": "0-byte stdout/stderr stream (normal when process prints nothing on that stream)"})
            else:
                issues.append({"path": rel, "issue": "empty_file", "detail": "0 bytes"})
        if rel.startswith("/") or ".." in rel.split("/") or "\\" in rel or "//" in rel:
            issues.append({"path": rel, "issue": "path_anomaly", "detail": rel})
    for p in dup_sums:
        issues.append({"path": p, "issue": "duplicate_in_sha256sums", "detail": p})
    hard_issues = [x for x in issues if x["issue"] != "empty_log_stream_benign"]
    n_total = len(files)
    bytes_total = sum(a["bytes"] for a in files.values())
    excl = {k: v for k, v in files.items() if k not in ("manifest.json", "SHA256SUMS.txt")}
    bytes_excl = sum(a["bytes"] for a in excl.values())
    summary = {
        "schema": "q12-glm-t6-integrity-audit/v1",
        "snapshot_dir": ROOT,
        "actual_total_files": n_total,
        "actual_total_bytes": bytes_total,
        "manifest_excl_count": manifest["file_count_excluding_two_manifests"],
        "manifest_excl_bytes": manifest["total_bytes_excluding_two_manifests"],
        "actual_excl_two_count": len(excl),
        "actual_excl_two_bytes": bytes_excl,
        "manifest_json_bytes": files.get("manifest.json", {}).get("bytes"),
        "sha256sums_txt_bytes": files.get("SHA256SUMS.txt", {}).get("bytes"),
        "diff_total_minus_excl": bytes_total - bytes_excl,
        "manifest_plus_sums_bytes": (files.get("manifest.json", {}).get("bytes", 0)
                                     + files.get("SHA256SUMS.txt", {}).get("bytes", 0)),
        "manifest_entry_count": len(man),
        "sha256sums_line_count": len(sums),
        "duplicate_sums": dup_sums,
        "issue_count": len(issues),
        "benign_empty_log_streams": benign_empty,
        "hard_issue_count": len(hard_issues),
        "issues": issues,
        "row_status_counts": {k: sum(1 for r in rows if r["status"] == k) for k in sorted(set(r["status"] for r in rows))},
        "task_declared_total_files": 243,
        "task_declared_total_bytes": 5366350,
        "all_ok": (n_total == 243 and bytes_total == 5366350 and len(excl) == 241 and bytes_excl == 5292804
                   and files["manifest.json"]["bytes"] + files["SHA256SUMS.txt"]["bytes"] == 73546
                   and not hard_issues),
        "manifest_gate": manifest.get("gate_conclusion"),
        "manifest_final_runs": manifest.get("final_runs"),
        "manifest_created_utc": manifest.get("created_utc"),
        "manifest_task": manifest.get("task"),
        "manifest_schema": manifest.get("schema"),
        "sha256_of_manifest": files.get("manifest.json", {}).get("sha256"),
        "sha256_of_sha256sums": files.get("SHA256SUMS.txt", {}).get("sha256"),
        "sha256_of_readme": files.get("README.md", {}).get("sha256"),
        "rows": rows,
    }
    with open(os.path.join(AUD, "audit-runs", "integrity-summary.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    with open(os.path.join(AUD, "02-T6-FILE-HASH-RECHECK.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(AUD, "03-T6-MISSING-EXTRA-AND-MISMATCH-REPORT.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["path", "issue", "detail"])
        w.writeheader()
        w.writerows(issues)
    print(json.dumps({k: v for k, v in summary.items() if k not in ("rows",)}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
