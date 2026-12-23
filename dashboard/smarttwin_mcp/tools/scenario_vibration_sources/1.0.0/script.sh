#!/usr/bin/env bash
# scenario_vibration_sources — KooChainRun list-vibration-sources — 진동 source_type·base_curve kind·relative_mode 목록
set -euo pipefail
export SHARED_DIR="$(cd "$(dirname "$0")"/../../_shared && pwd)"
python3 - <<'PY'
import json, os, sys
sys.path.insert(0, os.environ["SHARED_DIR"])
import kcr_tools as S

TOOL = "scenario_vibration_sources@1.0.0"


def go(args):
    r = S.run("list-vibration-sources", ["--json"], timeout=50)
    try:
        listing = json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        listing = None
    S.out({"ok": r.returncode == 0 and listing is not None, "rc": r.returncode, "sources": listing,
           "stderr": r.stderr[-1500:]}, 0 if r.returncode == 0 and listing is not None else 1)


S.main(go)
PY
