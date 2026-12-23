#!/usr/bin/env bash
# scenario_suggest_circuits — KooChainRun suggest-circuits — 파트 이름으로 진동 회로 후보 JSON(검토용)
set -euo pipefail
export SHARED_DIR="$(cd "$(dirname "$0")"/../../_shared && pwd)"
python3 - <<'PY'
import json, os, sys
sys.path.insert(0, os.environ["SHARED_DIR"])
import kcr_tools as S

TOOL = "scenario_suggest_circuits@1.0.0"


def go(args):
    import tempfile
    from stmc_exec import caller_identity, check_under, input_roots
    user = caller_identity()["username"]
    model = check_under(args["model"], input_roots(user), kind="file")
    with tempfile.TemporaryDirectory() as td:
        outp = os.path.join(td, "suggested_circuits.json")
        r = S.run("suggest-circuits", [model, "-o", outp] + (["--token"] if args.get("token") else []), timeout=290)
        result = S.read_json(outp)
    S.out({"ok": r.returncode == 0, "rc": r.returncode, "circuits": result,
           "stdout": r.stdout[-3000:], "stderr": r.stderr[-1500:]}, 0 if r.returncode == 0 else 1)


S.main(go)
PY
