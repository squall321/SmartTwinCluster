#!/usr/bin/env bash
# study_tell — 설계 연구 평가 알리기 — 바깥 평가 결과를 원장(evaluations.jsonl)에 덧붙임
set -euo pipefail
export SHARED_DIR="$(cd "$(dirname "$0")"/../../_shared && pwd)"
python3 - <<'PY'
import json, os, sys
sys.path.insert(0, os.environ["SHARED_DIR"])
import study_tools as S

TOOL = "study_tell@1.0.0"


def go(args, user):
    sdir = S.study_dir(args["study_dir"], user)
    argv = [sdir, "--input", "-"] + (["--source", args["source"]] if args.get("source") else [])
    r = S.run("tell", argv, stdin=json.dumps(args["evaluations"], ensure_ascii=False))
    if r["ok"]:
        import audit
        audit.record_event(actor=user, tool=TOOL, action="pipeline_step", summary=f"study tell {sdir} ({len(args['evaluations'])})",
                           target_kind="study", target_id=sdir, detail={"n": len(args["evaluations"]), "source": args.get("source")})
    S.out({**r, "study_dir": sdir}, 0 if r["ok"] else 1)


S.main(go)
PY
