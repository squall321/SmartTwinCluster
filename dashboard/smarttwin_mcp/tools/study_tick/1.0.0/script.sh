#!/usr/bin/env bash
# study_tick — 설계 연구 박자 한 번 — 다음 후보 덱을 짓고 prepare·submit(Slurm 잡), 끝난 평가를 거둠
set -euo pipefail
export SHARED_DIR="$(cd "$(dirname "$0")"/../../_shared && pwd)"
python3 - <<'PY'
import json, os, sys
sys.path.insert(0, os.environ["SHARED_DIR"])
import study_tools as S

TOOL = "study_tick@1.0.0"


def go(args, user):
    sdir = S.study_dir(args["study_dir"], user)
    S.recheck_study(sdir, user)
    r = S.run("tick", [sdir] + (["--n", str(args["n"])] if args.get("n") else []), timeout=1800)
    if r["ok"]:
        import audit
        audit.record_event(actor=user, tool=TOOL, action="pipeline_step", summary=f"study tick {sdir}",
                           target_kind="study", target_id=sdir, detail={"result": r.get("result")})
    S.out({**r, "study_dir": sdir}, 0 if r["ok"] else 1)


S.main(go)
PY
