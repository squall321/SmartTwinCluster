#!/usr/bin/env bash
# result_query — 잡의 deep 브리프 질의 — 파트 표·파트 하나·물리량 이력·사건
set -euo pipefail
export SHARED_DIR="$(cd "$(dirname "$0")"/../../_shared && pwd)"
python3 - <<'PY'
import os, re, sys
sys.path.insert(0, os.environ["SHARED_DIR"])
import brief_tools as B


def go(args, user):
    root = B.job_output(args, user)
    dirs, _ = B.brief_dirs(root)
    d = B.pick(root, dirs, args.get("run"))
    cmd = args["command"]
    argv = [d]
    if cmd in ("part", "series"):
        if args.get("part_id") is None:
            raise B.StmcError(f"{cmd} 에는 part_id 가 필요하다")
        argv.append(str(args["part_id"]))
    if cmd == "series":
        argv += ["--quantity", args.get("quantity", "von_mises"), "--points", str(args.get("points", 24))]
    q = B.query(cmd, *argv)
    B.out({**q, "report_dir": d}, 0 if q["ok"] else 1)


B.main(go)
PY
