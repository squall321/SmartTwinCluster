#!/usr/bin/env bash
# study_ask — 설계 연구 후보 받기 — 바깥 평가(LLM·사람)용 다음 후보 n 개
set -euo pipefail
export SHARED_DIR="$(cd "$(dirname "$0")"/../../_shared && pwd)"
python3 - <<'PY'
import json, os, sys
sys.path.insert(0, os.environ["SHARED_DIR"])
import study_tools as S

TOOL = "study_ask@1.0.0"


def go(args, user):
    sdir = S.study_dir(args["study_dir"], user)
    r = S.run("ask", [sdir, "--n", str(args.get("n", 1))])
    S.out({**r, "study_dir": sdir}, 0 if r["ok"] else 1)


S.main(go)
PY
