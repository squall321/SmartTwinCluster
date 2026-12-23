#!/usr/bin/env bash
# study_result — 설계 연구 평가 목록 — 한 쪽 20줄, 커서로 이어 받기
set -euo pipefail
export SHARED_DIR="$(cd "$(dirname "$0")"/../../_shared && pwd)"
python3 - <<'PY'
import json, os, sys
sys.path.insert(0, os.environ["SHARED_DIR"])
import study_tools as S

TOOL = "study_result@1.0.0"


def go(args, user):
    sdir = S.study_dir(args["study_dir"], user)
    argv = [sdir]
    for k in ("cursor", "sort", "status"):
        if args.get(k):
            argv += [f"--{k}", str(args[k])]
    r = S.run("result", argv)
    S.out({**r, "study_dir": sdir}, 0 if r["ok"] else 1)


S.main(go)
PY
