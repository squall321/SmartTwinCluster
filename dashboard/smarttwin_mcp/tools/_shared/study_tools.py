# 설계 연구(KooChainRun study) 도구 공통 — 연구 폴더 검사, 평가기 칸 허용 목록·시나리오 잠금, KooChainRun study 부르기
"""pyKooCAE PK-RL5(docs/design_study_20261212/pk_rl5_mcp.md). 연구 정의(평가기)는 서버 계정으로 도는 명령의 재료라
KooChainRun 이 막지 않는 칸을 여기서 본다.
- 연구 폴더는 호출자 작업 영역(work_roots) 안, 덱·기저는 입력 영역(input_roots) 안.
- 실행 명령을 통째로 받는 kooremapper·koomeshmodifier, 등록소를 바꾸는 recipes_dir, submit 인자 submit_args 는 받지 않는다.
- 시나리오는 경로든 객체든 읽어서 낙하 도구와 같은 잠금(scenario_builder — environment 는 서버 값, 문자열 안전 토큰)을 건다.
  경로만 보면 파일 안의 environment(solver_command 등)가 계산 노드에서 서비스 계정으로 돈다.
- study.json 은 호출자 영역 파일이라 밖에서 고칠 수 있다 — study_tick 은 부를 때마다 평가기를 다시 본다.
KooChainRun 이 낸 JSON 한 줄은 고치지 않고 싣는다(다시 들여쓰면 요약 상한을 넘는다).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

import scenario_builder as SB
from job_helpers import KOOCHAINRUN
from stmc_exec import StmcError, caller_identity, check_under, host_env, input_roots, work_roots

KINDS = ("fake", "dynaforge_kcr", "kmm_recipe_kcr")
EVAL_KEYS = {"kind", "kpis", "deck", "bases", "scenario", "batch", "poll_s", "timeout_h",
             "recipe", "version", "params", "flatten_includes"}
REFUSED = {"kooremapper": "실행할 명령을 통째로 받는 칸", "koomeshmodifier": "실행할 명령을 통째로 받는 칸",
           "recipes_dir": "레시피 등록소 위치를 바꾸는 칸", "submit_args": "submit 에 덧붙는 인자"}


def out(obj: dict, code: int = 0) -> None:
    print(json.dumps(obj, ensure_ascii=False, default=str))
    sys.exit(code)


def study_dir(path: str, user: str, *, new: bool = False) -> str:
    return check_under(path, work_roots(user), kind="new" if new else "dir")


def _env_params(env: dict) -> dict:
    """저장된 environment 에서 서버 environment 를 다시 셈할 값을 꺼낸다."""
    prec = next((k for k, v in SB.LSDYNA_SIFS.items() if v == env.get("lsdyna_apptainer_sif")), None)
    ip = (env.get("lsdyna_apptainer_env") or {}).get("LSTC_LICENSE_SERVER")
    if prec is None or not ip:
        raise StmcError("시나리오 environment 가 MCP 가 적은 꼴이 아니다(LS-DYNA SIF·라이선스 서버)")
    return {"lstc_ip": ip, "ncpu": env.get("ncpu", 2), "memory": env.get("memory", "4G"),
            "time_limit": env.get("time_limit", "12:00:00"), "precision": prec, "partition": env.get("partition")}


def secure_scenario(sc, user: str, res: dict) -> tuple[dict, list]:
    """경로면 읽어서, 잠금 키를 걷고 environment 를 서버 값으로. (시나리오, 걷어 낸 칸)."""
    if isinstance(sc, str):
        with open(check_under(sc, input_roots(user), kind="file"), encoding="utf-8") as f:
            sc = json.load(f)
    if not isinstance(sc, dict):
        raise StmcError("evaluator.scenario 는 시나리오 객체나 scenario.json 경로여야 한다")
    dropped: list = []
    safe = SB.strip_locked_overrides(sc, dropped) or {}
    try:
        env = SB.mode_environment(None, res["lstc_ip"], ncpu=res["ncpu"], memory=res["memory"],
                                  time_limit=res["time_limit"], precision=res["precision"], partition=res.get("partition"))
    except (ValueError, KeyError) as e:
        raise StmcError(f"시나리오 environment 를 만들지 못했다: {e}")
    safe["environment"] = {**env, **(safe.get("environment") or {})}
    return safe, dropped


def check_evaluator(ev, user: str, res: dict | None) -> tuple[dict, list]:
    """평가기를 검사해 안전한 사본과 걷어 낸 칸을 돌려준다. 받지 않는 칸·모르는 칸·영역 밖 경로는 StmcError.
    res 가 None 이면 시나리오 environment 값은 저장본에서 꺼낸다(study_tick 의 다시 보기)."""
    if ev is None:
        return None, []
    if not isinstance(ev, dict):
        raise StmcError("evaluator 는 객체여야 한다")
    bad = [f"{k}({REFUSED[k]})" for k in ev if k in REFUSED]
    if bad:
        raise StmcError(f"evaluator 의 이 칸은 MCP 로 받지 않는다: {', '.join(bad)} — 비우면 배포된 바이너리·등록소를 쓴다")
    unknown = sorted(k for k in ev if k not in EVAL_KEYS)
    if unknown:
        raise StmcError(f"evaluator 의 모르는 칸: {unknown} (받는 칸: {sorted(EVAL_KEYS)})")
    if ev.get("kind") not in KINDS:
        raise StmcError(f"evaluator.kind 는 {KINDS} 중 하나여야 한다: {ev.get('kind')!r}")
    out_ev = dict(ev)
    if ev.get("deck") is not None:
        out_ev["deck"] = check_under(str(ev["deck"]), input_roots(user), kind="file")
    if ev.get("bases") is not None:
        if not isinstance(ev["bases"], list):
            raise StmcError("evaluator.bases 는 경로 목록이어야 한다")
        out_ev["bases"] = [check_under(str(b), input_roots(user), kind="file") for b in ev["bases"]]
    dropped: list = []
    if ev.get("scenario") is not None:
        if res is None:
            if not isinstance(ev["scenario"], dict):
                raise StmcError("study.json 의 evaluator.scenario 가 객체가 아니다 — study_create 로 다시 만들 것")
            res = _env_params(ev["scenario"].get("environment") or {})
        out_ev["scenario"], dropped = secure_scenario(ev["scenario"], user, res)
    return out_ev, dropped


def recheck_study(sdir: str, user: str) -> None:
    """study.json 의 평가기가 MCP 가 적은 그대로인지(밖에서 고치지 않았는지) 본다."""
    try:
        with open(os.path.join(sdir, "study.json"), encoding="utf-8") as f:
            ev = json.load(f).get("evaluator")
    except (OSError, ValueError) as e:
        raise StmcError(f"study.json 을 읽지 못했다: {e}")
    # 다시 잠근 결과가 저장본과 같아야 한다 — environment 는 서버 값으로 다시 채우므로 걷힌 environment.* 칸은 늘 나온다.
    safe, dropped = check_evaluator(ev, user, None)
    if safe != ev:
        other = [d for d in dropped if not d.startswith("environment")]
        raise StmcError("study.json 의 evaluator 가 study_create 때 MCP 가 적은 꼴과 다르다(밖에서 고친 흔적)"
                        + (f" — 걷어 낼 칸: {other}" if other else "") + ". 연구를 study_create 로 다시 만들 것.")


def require(word: str) -> None:
    try:
        r = subprocess.run([KOOCHAINRUN, "study", word, "--help"], capture_output=True, text=True, timeout=60, env=host_env())
    except OSError as e:
        raise StmcError(f"KooChainRun 을 실행하지 못했다({KOOCHAINRUN}): {e}")
    if r.returncode != 0:
        need = "v145" if word == "tick" else "v144"
        raise StmcError(f"koochainrun_outdated — 이 헤드의 KooChainRun 에 `study {word}` 가 없다(SmartTwinPreprocessor {need} 이상 필요).")


def run(word: str, argv: list[str], *, stdin: str | None = None, timeout: int = 300) -> dict:
    """KooChainRun study <word> 를 한 번 부르고 낸 JSON 한 줄을 그대로 싣는다. next 는 도구 이름으로도 준다."""
    require(word)
    # host_env — KooChainRun 이 호스트에 없는 KooRemapper·KMM 을 apptainer 로 부를 때(v146~) PATH 에 apptainer 가 있어야 한다
    r = subprocess.run([KOOCHAINRUN, "study", word, *argv], input=stdin, capture_output=True, text=True, timeout=timeout,
                       env=host_env())
    line = (r.stdout.strip().splitlines() or [""])[-1]
    try:
        res = json.loads(line)
    except ValueError:
        raise StmcError(f"KooChainRun study {word} 가 JSON 을 내지 않았다(rc {r.returncode}): {r.stderr.strip()[-800:]}")
    nxt = res.get("next") if isinstance(res, dict) else None
    tool = None
    if isinstance(nxt, str) and nxt:
        w = nxt.split()[2] if nxt.startswith("KooChainRun study ") and len(nxt.split()) > 2 else nxt.split()[0]
        tool = "study_tick" if w == "run" else (f"study_{w}" if w in ("create", "ask", "tell", "tick", "status", "result") else None)
    return {"ok": r.returncode == 0, "rc": r.returncode, "result": res, "next_tool": tool}


def main(fn) -> None:
    try:
        fn(json.loads(os.environ.get("STMC_ARGS_JSON") or "{}"), caller_identity()["username"])
    except StmcError as e:
        out({"ok": False, "reason": str(e)}, 1)
    except subprocess.TimeoutExpired as e:
        out({"ok": False, "reason": f"KooChainRun study 가 {e.timeout}초 안에 끝나지 않았다 — 다음 tick 이 멈춘 후보부터 잇는다"}, 1)
    except Exception as e:  # noqa: BLE001
        out({"ok": False, "reason": f"{type(e).__name__}: {e}"}, 1)
