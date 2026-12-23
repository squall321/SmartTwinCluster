#!/usr/bin/env bash
# study_create — 설계 연구 만들기 — 정의(변수·목적·제약·평가기)를 연구 폴더에 study.json 으로
set -euo pipefail
export SHARED_DIR="$(cd "$(dirname "$0")"/../../_shared && pwd)"
python3 - <<'PY'
import json, os, sys
sys.path.insert(0, os.environ["SHARED_DIR"])
import study_tools as S

TOOL = "study_create@1.0.0"


def go(args, user):
    sdir = S.study_dir(args["study_dir"], user, new=True)
    spec = dict(args["spec"])
    dropped = []
    if spec.get("evaluator") is not None:
        ip = args.get("lstc_license_ip") or os.environ.get("STMC_LSTC_LICENSE_IP")
        if spec["evaluator"].get("scenario") is not None and not ip:
            raise S.StmcError("평가기에 시나리오가 있으면 lstc_license_ip 가 필요하다(서버 env STMC_LSTC_LICENSE_IP 도 없다)")
        res = {"lstc_ip": ip, "ncpu": args.get("ncpu", 2), "memory": args.get("memory", "4G"),
               "time_limit": args.get("time_limit", "12:00:00"), "precision": args.get("precision", "single"),
               "partition": args.get("partition")}
        spec["evaluator"], dropped = S.check_evaluator(spec["evaluator"], user, res)
    r = S.run("create", [sdir, "--spec", "-"], stdin=json.dumps(spec, ensure_ascii=False))
    if r["ok"]:
        import audit
        audit.record_event(actor=user, tool=TOOL, action="pipeline_step", summary=f"study create {sdir}",
                           target_kind="study", target_id=sdir, detail={"kind": (spec.get("evaluator") or {}).get("kind"), "scenario_dropped": dropped})
    S.out({**r, "study_dir": sdir, "scenario_dropped": dropped}, 0 if r["ok"] else 1)


S.main(go)
PY
