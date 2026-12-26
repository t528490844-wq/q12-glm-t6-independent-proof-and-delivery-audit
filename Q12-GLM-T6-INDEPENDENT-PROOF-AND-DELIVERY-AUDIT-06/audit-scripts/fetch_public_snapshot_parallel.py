# -*- coding: utf-8 -*-
"""Parallel read-only fetch (retry, resume) of the fixed public T6 snapshot."""
import concurrent.futures as cf, datetime, hashlib, json, os, urllib.parse, urllib.request

AUD = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis\deliver\v035\s151\Q12-GLM-T6-INDEPENDENT-PROOF-AND-DELIVERY-AUDIT-06"
ROOT = os.path.join(AUD, "audit-input", "t6-public-snapshot")
BASE = "https://t528490844-wq.github.io/q12-p2.1-t6-four-proof-gaps-closure/Q12-P2.1-T6-Four-Proof-Gaps-Closure-And-Exactness-Readiness/"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def fetch_one(rel):
    url = BASE + urllib.parse.quote(rel)
    p = os.path.join(ROOT, rel.replace("/", os.sep))
    last_err = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "q12-glm-audit/1.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                data = r.read()
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, "wb") as f:
                    f.write(data)
                return {"rel": rel, "url": url, "status": r.status, "bytes": len(data),
                        "sha256": sha(data), "error": None, "attempts": attempt + 1,
                        "fetched_utc": datetime.datetime.now(datetime.timezone.utc).isoformat()}
        except Exception as e:
            last_err = repr(e)
    return {"rel": rel, "url": url, "status": None, "bytes": 0, "sha256": None,
            "error": last_err, "attempts": 4,
            "fetched_utc": datetime.datetime.now(datetime.timezone.utc).isoformat()}


def main():
    manifest = json.load(open(os.path.join(ROOT, "manifest.json"), encoding="utf-8"))
    paths = sorted(manifest["files"].keys())
    with cf.ThreadPoolExecutor(max_workers=10) as ex:
        recs = list(ex.map(fetch_one, paths))
    for rel in ("manifest.json", "SHA256SUMS.txt", "README.md"):
        p = os.path.join(ROOT, rel)
        b = open(p, "rb").read()
        recs.append({"rel": rel, "url": BASE + rel, "status": 200, "bytes": len(b),
                     "sha256": sha(b), "error": None, "attempts": 0,
                     "fetched_utc": datetime.datetime.now(datetime.timezone.utc).isoformat()})
    out = {"schema": "q12-glm-t6-fetch-log/v1", "base_url": BASE,
           "fetched_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
           "file_count_manifest": len(paths), "record_count": len(recs), "records": recs}
    with open(os.path.join(AUD, "audit-input", "fetch-log.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    errs = [r["rel"] for r in recs if r["error"]]
    print(json.dumps({"manifest_files": len(paths), "records": len(recs),
                      "fetch_ok": len(recs) - len(errs), "errors": errs}, ensure_ascii=False))


if __name__ == "__main__":
    main()
