# -*- coding: utf-8 -*-
"""Independent read-only fetch of the fixed public T6 snapshot (no dev workspace access)."""
import datetime, hashlib, json, os, urllib.parse, urllib.request

AUD = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis\deliver\v035\s151\Q12-GLM-T6-INDEPENDENT-PROOF-AND-DELIVERY-AUDIT-06"
ROOT = os.path.join(AUD, "audit-input", "t6-public-snapshot")
BASE = "https://t528490844-wq.github.io/q12-p2.1-t6-four-proof-gaps-closure/Q12-P2.1-T6-Four-Proof-Gaps-Closure-And-Exactness-Readiness/"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def fetch(rel):
    url = BASE + urllib.parse.quote(rel)
    req = urllib.request.Request(url, headers={"User-Agent": "q12-glm-audit/1.0"})
    t0 = datetime.datetime.now(datetime.timezone.utc).isoformat()
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
            return {"rel": rel, "url": url, "status": r.status, "bytes": len(data),
                    "sha256": sha(data), "fetched_utc": t0, "error": None, "data": data}
    except Exception as e:
        return {"rel": rel, "url": url, "status": None, "bytes": 0, "sha256": None,
                "fetched_utc": t0, "error": repr(e), "data": None}


def main():
    manifest = json.load(open(os.path.join(ROOT, "manifest.json"), encoding="utf-8"))
    paths = sorted(manifest["files"].keys())
    recs = []
    for rel in paths:
        r = fetch(rel)
        if r["data"] is not None:
            p = os.path.join(ROOT, rel.replace("/", os.sep))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "wb") as f:
                f.write(r["data"])
        recs.append({k: r[k] for k in ("rel", "url", "status", "bytes", "sha256", "fetched_utc", "error")})
    # manifest + SHA256SUMS themselves (already fetched but re-record formally)
    for rel in ("manifest.json", "SHA256SUMS.txt", "README.md"):
        p = os.path.join(ROOT, rel)
        b = open(p, "rb").read() if os.path.isfile(p) else None
        recs.append({"rel": rel, "url": BASE + rel, "status": 200 if b is not None else None,
                     "bytes": len(b) if b is not None else 0, "sha256": sha(b) if b is not None else None,
                     "fetched_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                     "error": None if b is not None else "not fetched"})
    out = {"schema": "q12-glm-t6-fetch-log/v1", "base_url": BASE, "fetched_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
           "file_count_manifest": len(paths), "record_count": len(recs), "records": recs}
    with open(os.path.join(AUD, "audit-input", "fetch-log.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    ok = sum(1 for r in recs if r["error"] is None)
    print(json.dumps({"manifest_files": len(paths), "records": len(recs), "fetch_ok": ok,
                      "errors": [r["rel"] for r in recs if r["error"]]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
