# 결과 질의 도구(result_brief·result_query·result_compare) 공통 — 호출자 잡의 deep 브리프 폴더 찾기·고르기, 후처리 SIF 의 brief_query 부르기
"""brief_query(KooD3plotReader v57~)는 deep 산출 폴더의 report.brief.json 을 읽기만 한다. stdout 에 JSON 하나,
rc 0 이면 {command, answer, source, quality}, rc 2 이면 {command, error}. 경로는 받지 않고 잡으로만 찾는다
(find_owned_job — 호출자 영역 안), 브리프 폴더는 그 잡 output_dir 안(realpath)만 쓴다.
"""
from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys

from stmc_exec import StmcError, caller_identity, check_under, find_owned_job, host_env, user_area

SIF = "/opt/apptainers/SmartTwinPostprocessor.sif"
BRIEF = "report.brief.json"
MAX_DEPTH = 5
MAX_DIRS = 2000


def out(obj: dict, code: int = 0) -> None:
    print(json.dumps(obj, ensure_ascii=False, default=str))
    sys.exit(code)


def job_output(args: dict, user: str) -> str:
    """호출자 잡의 결과 폴더(output_dir, 없으면 work_dir)."""
    job_dir, row = find_owned_job(args, user)
    out_dir = (row or {}).get("output_dir") or job_dir
    if not os.path.isdir(out_dir):
        out_dir = job_dir
    return check_under(out_dir, [user_area(user)], kind="dir")


def brief_dirs(root: str) -> tuple[list[str], bool]:
    """root 아래 깊이 MAX_DEPTH 까지 report.brief.json 이 든 폴더(realpath 가 root 안). (목록, 잘림)."""
    root = os.path.realpath(root)
    found = []
    for dp, dns, fns in os.walk(root):
        depth = dp[len(root):].count(os.sep)
        if depth >= MAX_DEPTH:
            dns[:] = []
        if BRIEF in fns:
            real = os.path.realpath(dp)
            if real == root or real.startswith(root + os.sep):
                found.append(real)
                if len(found) >= MAX_DIRS:
                    return sorted(found), True
        dns.sort()
    return sorted(found), False


def pick(root: str, dirs: list[str], run: str | None) -> str:
    """run(output_dir 상대 경로 또는 Run 폴더 이름)으로 브리프 폴더 하나. 안 정해지면 StmcError(후보 포함)."""
    rel = {d: os.path.relpath(d, os.path.realpath(root)) for d in dirs}
    if run:
        run = run.strip("/")
        if ".." in run.split("/"):
            raise StmcError(f"run 에 '..' 를 쓸 수 없다: {run!r}")
        cands = [d for d, r in rel.items() if r == run or r.startswith(run + "/") or run in r.split("/")]
    else:
        cands = list(dirs)
    if len(cands) == 1:
        return cands[0]
    if not cands:
        raise StmcError(f"브리프 폴더를 못 찾았다(run={run!r}) — 이 잡의 브리프 폴더: {[rel[d] for d in dirs][:50]}")
    raise StmcError(f"run 이 하나로 정해지지 않는다 — 후보({len(cands)}): {[rel[d] for d in cands][:50]}")


def query(command: str, *argv: str, timeout: int = 120) -> dict:
    """brief_query 를 부른다. rc 0 → {ok:True, answer, source, quality}, rc 2 → {ok:False, error}.
    SIF 에 brief_query 가 없으면 postprocessor_outdated 로 StmcError."""
    prefix = shlex.split(os.environ.get("STMC_BRIEF_QUERY") or
                         f"apptainer exec --no-home --bind /data {SIF} python3 -m koo_deep_report.brief_query")
    r = subprocess.run(prefix + [command, *argv], capture_output=True, text=True, timeout=timeout, env=host_env())
    if "No module named koo_deep_report.brief_query" in r.stderr or "No module named koo_deep_report" in r.stderr:
        raise StmcError("postprocessor_outdated — 헤드 후처리 SIF 에 brief_query 가 없다(SmartTwinPostprocessor v57 이상 필요).")
    try:
        res = json.loads(r.stdout)
    except ValueError:
        raise StmcError(f"brief_query 가 JSON 을 내지 않았다(rc {r.returncode}): {r.stderr.strip()[-800:]}")
    if r.returncode == 0:
        return {"ok": True, **{k: res.get(k) for k in ("command", "answer", "source", "quality")}}
    return {"ok": False, "command": res.get("command"), "error": res.get("error") or r.stderr.strip()[-800:]}


def main(fn) -> None:
    try:
        fn(json.loads(os.environ.get("STMC_ARGS_JSON") or "{}"), caller_identity()["username"])
    except StmcError as e:
        out({"ok": False, "reason": str(e)}, 1)
    except subprocess.TimeoutExpired as e:
        out({"ok": False, "reason": f"brief_query 가 {e.timeout}초 안에 끝나지 않았다"}, 1)
    except Exception as e:  # noqa: BLE001
        out({"ok": False, "reason": f"{type(e).__name__}: {e}"}, 1)
