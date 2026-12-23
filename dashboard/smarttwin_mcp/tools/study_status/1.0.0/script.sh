#!/usr/bin/env bash
# study_status — 설계 연구 요약 — 진행·최선 후보(summary 1,500자 안) 또는 전체
set -euo pipefail
export SHARED_DIR="$(cd "$(dirname "$0")"/../../_shared && pwd)"
python3 - <<'PY'
import json, os, sys
sys.path.insert(0, os.environ["SHARED_DIR"])
import study_tools as S

TOOL = "study_status@1.0.0"


def go(args, user):
    sdir = S.study_dir(args["study_dir"], user)
    r = S.run("status", [sdir, "--view", args.get("view", "summary")])
    S.out({**r, "study_dir": sdir}, 0 if r["ok"] else 1)


S.main(go)
PY
