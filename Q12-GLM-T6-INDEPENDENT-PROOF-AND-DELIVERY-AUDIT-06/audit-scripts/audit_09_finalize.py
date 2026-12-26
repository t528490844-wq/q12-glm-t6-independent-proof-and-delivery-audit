# -*- coding: utf-8 -*-
"""Audit 09: generate EVIDENCE-INDEX.csv, AUDIT-MANIFEST.json, SHA256SUMS.txt; verify."""
import csv, datetime, hashlib, json, os, sys

AUD = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis\deliver\v035\s151\Q12-GLM-T6-INDEPENDENT-PROOF-AND-DELIVERY-AUDIT-06"
SELF = ("EVIDENCE-INDEX.csv", "AUDIT-MANIFEST.json", "SHA256SUMS.txt")

PURPOSE = [
    ("README.md", "audit package readme"),
    ("FINAL-INDEPENDENT-AUDIT-REPORT.md", "final independent audit report (13 questions, findings, gates)"),
    ("01-T6-DELIVERY-INTEGRITY-AUDIT.md", "priority 1 delivery integrity audit report"),
    ("02-T6-FILE-HASH-RECHECK.csv", "243-row file hash recheck"),
    ("03-T6-MISSING-EXTRA-AND-MISMATCH-REPORT.csv", "missing/extra/mismatch issue list"),
    ("04-TORSO-INDEPENDENT-PROOF-AUDIT.md", "TORSO independent proof audit"),
    ("05-HEAD-INDEPENDENT-PROOF-AUDIT.md", "HEAD independent proof audit"),
    ("06-CLAV-INDEPENDENT-PROOF-AUDIT.md", "CLAV independent proof audit"),
    ("07-HAND-INDEPENDENT-PROOF-AUDIT.md", "HAND independent proof audit"),
    ("08-18-PART-STATUS-RECOUNT.csv", "18-part status recount"),
    ("09-18-PART-STATUS-COUNT-DISCREPANCY.md", "18-part count discrepancy report (real counting error)"),
    ("10-18-PART-COMPOSITION-EXACTNESS-AUDIT.md", "18-part composition exactness audit"),
    ("11-216-OBLIGATION-INDEPENDENT-RECHECK.csv", "216 obligation matrix independent recheck"),
    ("12-14-GATE-INDEPENDENT-RECHECK.md", "14-gate independent recheck"),
    ("13-35-RUN-LOG-INTEGRITY-AUDIT.csv", "34-run log integrity audit"),
    ("14-9-FINAL-RUNS-INDEPENDENT-RECHECK.md", "run count and final 9 runs recheck"),
    ("15-RESEARCH-SCRIPT-REPRODUCTION-LOG.md", "research script reproduction log"),
    ("16-T4-T5-FROZEN-BASELINE-AUDIT.md", "T4/T5 frozen baseline audit"),
    ("17-T5-166-ITEM-HASH-RECHECK.csv", "T5 166-item hash recheck"),
    ("audit-input/fetch-log.json", "public snapshot fetch log (244 GET)"),
    ("audit-input/t6-public-snapshot/", "T6 public snapshot read-only copy"),
    ("audit-scripts/", "all audit scripts"),
    ("audit-runs/", "audit run outputs and logs"),
    ("audit-repro/", "reproduction script copies (minimal patch)"),
]

EVIDENCE = [
    ("EV-01", "243 files / 5,366,350 bytes; excl two manifests 241 / 5,292,804; diff 73,546 = 43,746 + 29,800", "01-T6-DELIVERY-INTEGRITY-AUDIT.md", "A"),
    ("EV-02", "243-row hash recheck: 241 OK + 2 self-referential; hard_issue_count=0", "02-T6-FILE-HASH-RECHECK.csv", "A"),
    ("EV-03", "issue list: 34 benign empty log streams, no hard issues", "03-T6-MISSING-EXTRA-AND-MISMATCH-REPORT.csv", "A"),
    ("EV-04", "TORSO PARTIAL: structure/bound/L1-L7 confirmed; executable enumerator NOT PROVEN; 15/15 coverage hardcoded", "04-TORSO-INDEPENDENT-PROOF-AUDIT.md", "B/A"),
    ("EV-05", "HEAD PARTIAL: deg 36/6 and constant LC independently reproduced (closed form); Sturm QF NOT PROVEN", "05-HEAD-INDEPENDENT-PROOF-AUDIT.md", "A/B"),
    ("EV-06", "CLAV PROVEN (research): 14/14 d2, strata, decisions; factorization 729 grid; v2 retraction valid", "06-CLAV-INDEPENDENT-PROOF-AUDIT.md", "A/B"),
    ("EV-07", "HAND CONDITIONAL: transcendental field, 20/20 nonconvex, mirror, delta64, conflict witnesses", "07-HAND-INDEPENDENT-PROOF-AUDIT.md", "A"),
    ("EV-08", "18-part recount: md 13/3/2 vs result json 14/2/2; part 1 conflict", "08-18-PART-STATUS-RECOUNT.csv", "E"),
    ("EV-09", "count discrepancy = real counting error; correct 13/3/2; script line 303 hardcodes PROVEN", "09-18-PART-STATUS-COUNT-DISCREPANCY.md", "E"),
    ("EV-10", "cross-18: 15 overlap witnesses, mask 0x60, 6/7 disjoint, 11 junctions, composition PARTIAL", "10-18-PART-COMPOSITION-EXACTNESS-AUDIT.md", "A"),
    ("EV-11", "216 matrix: 216 unique IDs, L1 216/L2 60/L3 216/L4 0/L5 0, all NOT-PROVEN/NOT-RUN", "11-216-OBLIGATION-INDEPENDENT-RECHECK.csv", "A"),
    ("EV-12", "14 gates match T6; G-P2F-PROOF=NOT PASS; G2_authorized=false", "12-14-GATE-INDEPENDENT-RECHECK.md", "A"),
    ("EV-13", "run log: 34 runs (24 failed + 9 final + 1 retracted); README claims 35", "13-35-RUN-LOG-INTEGRITY-AUDIT.csv", "E/A"),
    ("EV-14", "final 9 runs: exit 0, runner_all_ok, result all_ok, script sha match; README 35 error", "14-9-FINAL-RUNS-INDEPENDENT-RECHECK.md", "A/E"),
    ("EV-15", "reproduction: 6/9 reproduced exactly; 3/9 blocked by missing t4_poly", "15-RESEARCH-SCRIPT-REPRODUCTION-LOG.md", "A/B"),
    ("EV-16", "T4/T5 baseline: T5 168/1,376,043/71f1f911, 166/166; T4 364/13,889,365/2cf122d1; T5-FROZEN-01 preserved", "16-T4-T5-FROZEN-BASELINE-AUDIT.md", "A"),
    ("EV-17", "T5 166-item hash recheck all OK", "17-T5-166-ITEM-HASH-RECHECK.csv", "A"),
    ("EV-18", "independent math checks raw output (TORSO/HEAD/CLAV/HAND)", "audit-runs/math-checks.json", "A"),
    ("EV-19", "cross-18 independent witness verification raw output", "audit-runs/cross18-independent.json", "A"),
    ("EV-20", "baseline audit raw output", "audit-runs/baseline-audit.json", "A"),
    ("EV-21", "reproduction log raw output", "audit-runs/repro-log.json", "A/B"),
    ("EV-22", "integrity summary raw output", "audit-runs/integrity-summary.json", "A"),
    ("EV-23", "216 matrix recheck raw output", "audit-runs/matrix-recheck.json", "A"),
    ("EV-24", "18-part recount raw output", "audit-runs/18part-recount.json", "E"),
    ("EV-25", "run log audit raw output", "audit-runs/runlog-audit.json", "A"),
    ("EV-26", "fetch log raw output", "audit-input/fetch-log.json", "A"),
]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def purpose_of(rel):
    for pref, desc in PURPOSE:
        if rel == pref or rel.startswith(pref):
            return desc
    return "audit artifact"


def enumerate_files():
    out = []
    for r, ds, fs in os.walk(AUD):
        ds[:] = [d for d in ds if d != "__pycache__"]
        for f in fs:
            p = os.path.join(r, f)
            rel = os.path.relpath(p, AUD).replace("\\", "/")
            if rel in SELF:
                continue
            out.append({"path": rel, "bytes": os.path.getsize(p), "sha256": sha(p)})
    out.sort(key=lambda x: x["path"])
    return out


def main():
    verify_only = "--verify" in sys.argv
    files = enumerate_files()
    fmap = {e["path"]: e for e in files}
    total = sum(e["bytes"] for e in files)
    if not verify_only:
        # EVIDENCE-INDEX.csv
        with open(os.path.join(AUD, "EVIDENCE-INDEX.csv"), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["evidence_id", "conclusion_or_item", "file", "bytes", "sha256", "grade"])
            for eid, concl, path, grade in EVIDENCE:
                e = fmap.get(path)
                if e is None:
                    raise SystemExit("missing evidence file: " + path)
                w.writerow([eid, concl, path, e["bytes"], e["sha256"], grade])
        # AUDIT-MANIFEST.json
        man = {
            "schema": "q12-glm-t6-audit-manifest/v1",
            "task": "Q12-GLM-T6-INDEPENDENT-PROOF-AND-DELIVERY-AUDIT-06",
            "audit_object_url": "https://t528490844-wq.github.io/q12-p2.1-t6-four-proof-gaps-closure/Q12-P2.1-T6-Four-Proof-Gaps-Closure-And-Exactness-Readiness/",
            "snapshot_fetched_utc": "2026-12-26T14:00:40.648292+00:00",
            "created_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "gate_conclusion": {"G-P2F-PROOF": "NOT PASS", "recommend_pass": False, "G2_authorized": False},
            "overall_audit_verdict": "PARTIAL",
            "file_count_excluding_three_manifests": len(files),
            "total_bytes_excluding_three_manifests": total,
            "excluded_self_referential_files": list(SELF),
            "files": {e["path"]: {"bytes": e["bytes"], "sha256": e["sha256"], "purpose": purpose_of(e["path"])} for e in files},
        }
        with open(os.path.join(AUD, "AUDIT-MANIFEST.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(man, f, ensure_ascii=False, indent=2)
    # SHA256SUMS.txt: all files except SHA256SUMS.txt (includes manifest + evidence index)
    all_now = []
    for r, ds, fs in os.walk(AUD):
        ds[:] = [d for d in ds if d != "__pycache__"]
        for f in fs:
            p = os.path.join(r, f)
            rel = os.path.relpath(p, AUD).replace("\\", "/")
            if rel == "SHA256SUMS.txt":
                continue
            all_now.append((rel, sha(p), os.path.getsize(p)))
    all_now.sort()
    if not verify_only:
        with open(os.path.join(AUD, "SHA256SUMS.txt"), "w", encoding="utf-8", newline="\n") as f:
            for rel, h, _ in all_now:
                f.write("%s  %s\n" % (h, rel))
    # verify
    sums = {}
    for l in open(os.path.join(AUD, "SHA256SUMS.txt"), encoding="utf-8").read().splitlines():
        h, p = l.split("  ", 1)
        sums[p] = h
    bad = [rel for rel, h, _ in all_now if sums.get(rel) != h]
    missing = [rel for rel, h, _ in all_now if rel not in sums]
    man = json.load(open(os.path.join(AUD, "AUDIT-MANIFEST.json"), encoding="utf-8"))
    man_bad = [p for p, v in man["files"].items() if fmap.get(p, {}).get("sha256") != v["sha256"]]
    print(json.dumps({
        "manifest_file_count": len(man["files"]),
        "manifest_total_bytes": man["total_bytes_excluding_three_manifests"],
        "sums_lines": len(sums),
        "all_now_count": len(all_now),
        "verify_mismatches": bad[:10],
        "verify_missing": missing[:10],
        "manifest_mismatches": man_bad[:10],
        "verify_all_ok": (not bad and not missing and not man_bad and len(sums) == len(all_now)),
    }, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
