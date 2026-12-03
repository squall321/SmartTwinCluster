#!/usr/bin/env bash
# result_compare — 두 런의 deep 브리프 비교 — 같은 파트의 σ_vm·ε_p·변위·안전율 차이
set -euo pipefail
export SHARED_DIR="$(cd "$(dirname "$0")"/../../_shared && pwd)"
python3 - <<'PY'
import os, re, sys
sys.path.insert(0, os.environ["SHARED_DIR"])
import brief_tools as B


def go(args, user):
    picked = []
    for side in ("a", "b"):
        sel = args[side]
        root = B.job_output(sel, user)
        dirs, _ = B.brief_dirs(root)
        picked.append(B.pick(root, dirs, sel.get("run")))
    q = B.query("compare", *picked)
    B.out({**q, "report_dir_a": picked[0], "report_dir_b": picked[1]}, 0 if q["ok"] else 1)


B.main(go)
PY
