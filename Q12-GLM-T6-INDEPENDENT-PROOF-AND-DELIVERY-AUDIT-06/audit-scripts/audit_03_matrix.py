# -*- coding: utf-8 -*-
"""Audit 03: independent recheck of the 216-obligation matrix."""
import csv, json, os

AUD = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis\deliver\v035\s151\Q12-GLM-T6-INDEPENDENT-PROOF-AND-DELIVERY-AUDIT-06"
ROOT = os.path.join(AUD, "audit-input", "t6-public-snapshot")


def main():
    m = json.load(open(os.path.join(ROOT, "PROOF-OBLIGATION-MATRIX-216.json"), encoding="utf-8"))
    e = m["entries"]
    ids = [x["certificate_id"] for x in e]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    cnt = {k: 0 for k in ("L1", "L2", "L3", "L4", "L5")}
    rows = []
    bad_fields = 0
    t6_verdicts = {}
    for x in e:
        fl = x["five_level_separation"]
        cnt["L1"] += 1 if fl["L1_research_evidence_exists"] else 0
        cnt["L2"] += 1 if fl["L2_research_validation_passed_research_scope"] else 0
        cnt["L3"] += 1 if fl["L3_software_certificate_preparation_complete"] else 0
        cnt["L4"] += 1 if fl["L4_production_software_certificate_complete"] else 0
        cnt["L5"] += 1 if fl["L5_formal_test_passed"] else 0
        t6v = x.get("t6_review", {}).get("t6_verdict", "UNCHANGED")
        t6_verdicts[t6v] = t6_verdicts.get(t6v, 0) + 1
        ev = x.get("evidence_files_and_sha256") or []
        ev_in_snap = []
        for item in ev:
            p = item.get("path_t3_relative", "")
            ev_in_snap.append(p if p and os.path.isfile(os.path.join(ROOT, p)) else "NOT_IN_T6_SNAPSHOT")
        # structural field completeness
        need = ["certificate_id", "part_id", "mathematical_proposition", "algorithm", "input_domain",
                "expected_implementation_behavior", "counterexamples_and_boundary_inputs",
                "research_validation_result", "formal_software_certificate_status", "formal_test_status",
                "evidence_files_and_sha256", "dependencies", "incomplete_reason",
                "required_subsequent_authorization", "five_level_separation", "t6_review"]
        miss = [k for k in need if k not in x]
        if miss:
            bad_fields += 1
        rows.append({
            "certificate_id": x["certificate_id"], "part_id": x.get("part_id"),
            "sc_class": x.get("sc_class") or x.get("base_sc_class") or "",
            "counted_in_144": x.get("counted_in_144"),
            "L1": fl["L1_research_evidence_exists"], "L2": fl["L2_research_validation_passed_research_scope"],
            "L3": fl["L3_software_certificate_preparation_complete"],
            "L4": fl["L4_production_software_certificate_complete"], "L5": fl["L5_formal_test_passed"],
            "formal_software_certificate_status": x.get("formal_software_certificate_status"),
            "formal_test_status": x.get("formal_test_status"),
            "t6_verdict": t6v,
            "evidence_count": len(ev),
            "evidence_paths_present_in_t6_snapshot": sum(1 for p in ev_in_snap if p != "NOT_IN_T6_SNAPSHOT"),
            "evidence_paths_external_to_t6_snapshot": sum(1 for p in ev_in_snap if p == "NOT_IN_T6_SNAPSHOT"),
            "missing_required_fields": ";".join(miss),
        })
    out = {
        "schema": "q12-glm-t6-matrix-recheck/v1",
        "entry_count": len(e),
        "unique_ids": len(set(ids)),
        "duplicate_ids": dup,
        "recomputed_counts": cnt,
        "declared_counts": m["counts_after_t6"],
        "counts_match": cnt == m["counts_after_t6"],
        "subset_144_count": m["subset_144_count"],
        "extra_72_count": m["extra_72_count"],
        "entries_with_missing_fields": bad_fields,
        "t6_verdict_distribution": t6_verdicts,
        "part_t6_verdicts": m["part_t6_verdicts"],
        "all_ok": (len(e) == 216 and len(set(ids)) == 216 and not dup and cnt == {"L1": 216, "L2": 60, "L3": 216, "L4": 0, "L5": 0}
                   and bad_fields == 0 and m["subset_144_count"] == 144 and m["extra_72_count"] == 72),
        "rows": rows,
    }
    with open(os.path.join(AUD, "audit-runs", "matrix-recheck.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    with open(os.path.join(AUD, "11-216-OBLIGATION-INDEPENDENT-RECHECK.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
