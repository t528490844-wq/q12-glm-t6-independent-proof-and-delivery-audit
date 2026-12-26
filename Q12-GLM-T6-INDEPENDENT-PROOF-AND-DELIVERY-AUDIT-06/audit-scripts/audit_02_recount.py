# -*- coding: utf-8 -*-
"""Audit 02: 18-part status recount from public snapshot detail sources."""
import csv, json, os, re

AUD = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis\deliver\v035\s151\Q12-GLM-T6-INDEPENDENT-PROOF-AND-DELIVERY-AUDIT-06"
ROOT = os.path.join(AUD, "audit-input", "t6-public-snapshot")


def main():
    res = json.load(open(os.path.join(ROOT, "12-execution-logs", "T6_cross_18_v2", "out__result.json"), encoding="utf-8"))
    matrix = json.load(open(os.path.join(ROOT, "PROOF-OBLIGATION-MATRIX-216.json"), encoding="utf-8"))
    readme = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    md18 = open(os.path.join(ROOT, "18-PART-CROSS-EXACTNESS-AUDIT.md"), encoding="utf-8").read()
    gate = open(os.path.join(ROOT, "G-P2F-PROOF-GATE-REASSESSMENT.md"), encoding="utf-8").read()

    # 1) extract detail-table statuses from 18-PART md
    md_table = {}
    for line in md18.splitlines():
        m = re.match(r"^\|\s*([0-9,]+)\s*\|\s*([^|]+?)\s*\|\s*(PROVEN|PARTIAL|CONDITIONAL|NOT-PROVEN|NOT-RUN|UNVERIFIED|BLOCKED)\s*\|", line)
        if m:
            ids = [int(x) for x in m.group(1).split(",")]
            for pid in ids:
                md_table[pid] = m.group(3)
    # 2) extract README table statuses
    readme_table = {}
    for line in readme.splitlines():
        m = re.match(r"^\|\s*`?UG-([A-Z]+)-01`?\s*\|\s*([^|]+?)\s*\|\s*\*\*(PROVEN（研究层）|PARTIAL|CONDITIONAL / PARTIAL)\*\*", line)
        if m:
            readme_table[m.group(1)] = m.group(3)
    # 3) result JSON statuses
    json_status = {r["part_id"]: r["exact_sdf_research_status"] for r in res["part_status_matrix"]}
    # 4) matrix t6 verdicts
    matrix_verdict = {int(k): v["verdict"] for k, v in matrix["part_t6_verdicts"].items()}
    # 5) gate report narrative
    gate_claims = re.findall(r"18 部件精确数学证明状态[：:]\s*([^\n。]+)", gate)

    rows = []
    for pid in range(1, 19):
        md = md_table.get(pid, "NOT-FOUND")
        js = json_status.get(pid, "NOT-FOUND")
        mv = matrix_verdict.get(pid, "UNCHANGED_FROM_T4")
        rows.append({"part_id": pid, "status_in_18part_md_table": md, "status_in_T6_cross_18_result_json": js,
                     "status_in_216_matrix_t6_review": mv,
                     "consistent": (md == js == (mv if pid in matrix_verdict else md))})
    counts = {}
    for key in ("status_in_18part_md_table", "status_in_T6_cross_18_result_json"):
        c = {}
        for r in rows:
            c[r[key]] = c.get(r[key], 0) + 1
        counts[key] = c
    # composition / other claims from result JSON
    overlaps = res["wrist_L_forearm_L_overlap"]
    mutex = res["shell_inner_mutex_certificate"]
    junctions = res["junction_overlap_witnesses"]
    out = {
        "schema": "q12-glm-t6-18part-recount/v1",
        "rows": rows,
        "counts_from_18part_md_table": counts["status_in_18part_md_table"],
        "counts_from_cross_result_json": counts["status_in_T6_cross_18_result_json"],
        "counts_from_216_matrix": {"PROVEN": sum(1 for r in rows if r["status_in_216_matrix_t6_review"] == "PROVEN"),
                                   "PARTIAL": sum(1 for r in rows if r["status_in_216_matrix_t6_review"] == "PARTIAL"),
                                   "CONDITIONAL": sum(1 for r in rows if r["status_in_216_matrix_t6_review"] == "CONDITIONAL"),
                                   "UNCHANGED": sum(1 for r in rows if r["status_in_216_matrix_t6_review"] == "UNCHANGED_FROM_T4")},
        "summary_claims": {"README": "14 PROVEN / 2 PARTIAL (6,7) / 2 CONDITIONAL (16,17)",
                           "18part_md_header": "14 PROVEN / 2 PARTIAL / 2 CONDITIONAL",
                           "18part_md_count_line": "PROVEN 14 / PARTIAL 2 / CONDITIONAL 2",
                           "cross_result_json_status_counts": res["status_counts"],
                           "gate_report_claims": gate_claims},
        "discrepancy": {
            "head_part1": {"md_table": md_table.get(1), "result_json": json_status.get(1),
                           "matrix_216": matrix_verdict.get(1),
                           "head_proof_doc_status": "PARTIAL (UG-HEAD-01-REMAIN NOT-PROVEN)"},
            "delta_proven": counts["status_in_18part_md_table"].get("PROVEN", 0) - counts["status_in_T6_cross_18_result_json"].get("PROVEN", 0),
            "delta_partial": counts["status_in_18part_md_table"].get("PARTIAL", 0) - counts["status_in_T6_cross_18_result_json"].get("PARTIAL", 0),
        },
        "cross_checks": {
            "wrist_forearm_overlap_witness_count": overlaps["witness_count"],
            "wrist_forearm_first_witness": overlaps["first_witness"],
            "wrist_forearm_status": overlaps["status"],
            "mutex_mask": mutex["MUTEX_MASK"],
            "mutex_gap": mutex["gap"],
            "mutex_disjoint_proven": mutex["disjoint_proven"],
            "junction_pairs": [x["pair"] for x in junctions],
            "junction_all_certified": all(x["overlap_certified"] for x in junctions),
        },
        "all_ok": (counts["status_in_18part_md_table"] == {"PROVEN": 13, "PARTIAL": 3, "CONDITIONAL": 2}
                   and counts["status_in_T6_cross_18_result_json"] == {"PROVEN": 14, "PARTIAL": 2, "CONDITIONAL": 2}
                   and overlaps["witness_count"] == 15 and mutex["disjoint_proven"] is True
                   and all(x["overlap_certified"] for x in junctions)),
    }
    with open(os.path.join(AUD, "audit-runs", "18part-recount.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    with open(os.path.join(AUD, "08-18-PART-STATUS-RECOUNT.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
