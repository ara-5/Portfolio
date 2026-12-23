"""Read Lighthouse JSON reports and fail if accessibility, best practices or SEO
drop below the threshold. Performance is printed but never fails the build:
throttled scores on shared CI runners swing too much to gate on.

    python tools/lighthouse_gate.py report1.json [report2.json ...] [--min 0.9]"""
import json
import sys

GATED = ("accessibility", "best-practices", "seo")

if __name__ == "__main__":
    args = sys.argv[1:]
    minimum = 0.9
    if "--min" in args:
        i = args.index("--min")
        minimum = float(args[i + 1])
        del args[i:i + 2]
    failed = False
    for path in args:
        with open(path, encoding="utf-8") as fh:
            r = json.load(fh)
        cats = r["categories"]
        line = " · ".join(f"{k} {round(v['score'] * 100)}" for k, v in cats.items() if v.get("score") is not None)
        print(f"{r['finalDisplayedUrl']}\n  {line}")
        for k in GATED:
            score = cats.get(k, {}).get("score")
            if score is not None and score < minimum:
                failed = True
                print(f"  FAIL {k} {round(score * 100)} < {round(minimum * 100)}")
                for a in cats[k]["auditRefs"]:
                    audit = r["audits"][a["id"]]
                    if a.get("weight") and audit.get("score") is not None and audit["score"] < 1:
                        print(f"       - {audit['title']}")
    sys.exit(1 if failed else 0)
