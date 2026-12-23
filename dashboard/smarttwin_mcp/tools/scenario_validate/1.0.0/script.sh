#!/usr/bin/env bash
# scenario_validate — KooChainRun validate-scenario — scenario.json 검사만(runner_config 를 쓰지 않음)
set -euo pipefail
export SHARED_DIR="$(cd "$(dirname "$0")"/../../_shared && pwd)"
python3 - <<'PY'
import json, os, sys
sys.path.insert(0, os.environ["SHARED_DIR"])
import kcr_tools as S

TOOL = "scenario_validate@1.0.0"


def go(args):
    import tempfile
    from stmc_exec import caller_identity, check_under, input_roots
    user = caller_identity()["username"]
    with tempfile.TemporaryDirectory() as td:
        if args.get("scenario") is not None:
            path = os.path.join(td, "scenario.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(args["scenario"], f, ensure_ascii=False)
        else:
            path = check_under(args["scenario_path"], input_roots(user), kind="file")
        argv = [path] + (["--yes"] if args.get("yes") else []) + ["--mode", args.get("mode", "cumulative")]
        r = S.run("validate-scenario", argv, timeout=110)
    verdict = {0: "pass", 1: "error", 2: "vibration_doe_limit", 3: "unsupported_format"}.get(r.returncode, "error")
    S.out({"ok": r.returncode == 0, "verdict": verdict, "rc": r.returncode,
           "stdout": r.stdout[-6000:], "stderr": r.stderr[-1500:]}, 0 if r.returncode == 0 else 1)


S.main(go)
PY
