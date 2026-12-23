# 설계 연구 도구 시험 — study_* 여섯: 호출자 영역 연구 폴더만, 평가기 위험 칸 거절·시나리오 잠금, study_tick 은 study.json 다시 보기, 판 낮음 거절
"""가짜 KooChainRun(STMC_KOOCHAINRUN)이 `study <낱말>` 의 인자·표준 입력을 적고 JSON 한 줄을 낸다. create 는 받은 정의를
study.json 으로 적는다(진짜처럼). FAKE_KCR_MISSING 에 든 낱말은 --help 가 실패한다. 가짜 backend·시험 사용자 영역은 conftest.py.
"""
from __future__ import annotations

import json
import os

import pytest

FAKE = r'''#!/usr/bin/env python3
import json, os, sys
args = sys.argv[1:]
data = sys.stdin.read() if "-" in args else ""
with open(os.environ["FAKE_KCR_LOG"], "a") as f:
    f.write(json.dumps({"argv": args, "stdin": data}) + "\n")
if args[-1] == "--help":
    name = args[1] if args[0] == "study" else args[0]
    sys.exit(2 if name in os.environ.get("FAKE_KCR_MISSING", "").split(",") else 0)
if args[0] == "study":
    word, d = args[1], args[2]
    if word == "create":
        os.makedirs(d, exist_ok=True)
        spec = json.loads(data)
        json.dump({"format": "pykoocae-study", "evaluator": spec.get("evaluator"), "study": spec["study"]}, open(os.path.join(d, "study.json"), "w"))
        print(json.dumps({"ok": True, "created": True, "next": f"KooChainRun study run {d}"}))
    elif word == "tick":
        print(json.dumps({"ok": True, "state": "running", "submitted": 1, "wait_s": 60, "next": "tick"}))
    elif word == "status":
        print(json.dumps({"study": "abc", "state": "idle", "next": f"KooChainRun study result {d}"}))
    else:
        print(json.dumps({"word": word, "argv": args[2:]}))
elif args[0] == "list-vibration-sources":
    print(json.dumps({"sources": ["base_accel"], "curve_kinds": ["sine"], "relative_modes": ["none"]}))
elif args[0] == "validate-scenario":
    print("검사: 통과" if "bad" not in open(args[1]).read() else "🔴 오류"); sys.exit(0 if "bad" not in open(args[1]).read() else 1)
'''


@pytest.fixture
def kcr(tmp_path, monkeypatch):
    fake = tmp_path / "KooChainRun"
    fake.write_text(FAKE)
    fake.chmod(0o755)
    log = tmp_path / "kcr.log"
    monkeypatch.setenv("STMC_KOOCHAINRUN", str(fake))
    monkeypatch.setenv("FAKE_KCR_LOG", str(log))
    monkeypatch.delenv("FAKE_KCR_MISSING", raising=False)
    return lambda: [json.loads(l) for l in log.read_text().splitlines()] if log.exists() else []


SPEC = {"study": {"objectives": [{"kpi": "y", "goal": "min"}],
                  "variables": [{"name": "x", "owner": "pykoocae", "kind": "deck_param", "bounds": [0, 1]}], "budget": {"evals": 4}},
        "evaluator": {"kind": "fake", "kpis": {"y": {"func": "branin"}}}}


def _calls(log, word):
    return [c for c in log() if c["argv"][:2] == ["study", word] and c["argv"][-1] != "--help"]


def test_create_tick_status_round_trip(registry, area, run_as, kcr):
    mine, _ = area
    sdir = str(mine / "study1")
    out = run_as("study_create", {"study_dir": sdir, "spec": SPEC})
    assert out["ok"] and out["result"]["created"] and out["next_tool"] == "study_tick", out
    assert json.loads(_calls(kcr, "create")[-1]["stdin"])["evaluator"]["kind"] == "fake"
    out = run_as("study_tick", {"study_dir": sdir, "n": 2})
    assert out["ok"] and out["result"]["wait_s"] == 60 and out["next_tool"] == "study_tick", out
    assert _calls(kcr, "tick")[-1]["argv"] == ["study", "tick", sdir, "--n", "2"]
    out = run_as("study_status", {"study_dir": sdir})
    assert out["ok"] and out["next_tool"] == "study_result", out
    out = run_as("study_result", {"study_dir": sdir, "sort": "best", "status": "done"})
    assert _calls(kcr, "result")[-1]["argv"] == ["study", "result", sdir, "--sort", "best", "--status", "done"], out
    out = run_as("study_tell", {"study_dir": sdir, "source": "llm", "evaluations": [{"candidate": {"values": {"x": 0.5}}}]})
    assert out["ok"] and json.loads(_calls(kcr, "tell")[-1]["stdin"]) == [{"candidate": {"values": {"x": 0.5}}}], out


def test_refused_evaluator_fields_and_foreign_dirs(registry, area, run_as, kcr):
    mine, theirs = area
    for bad in ({"kind": "dynaforge_kcr", "kooremapper": "/bin/sh"}, {"kind": "kmm_recipe_kcr", "recipes_dir": "/tmp"},
                {"kind": "fake", "submit_args": ["--x"]}, {"kind": "fake", "weird": 1}):
        out = run_as("study_create", {"study_dir": str(mine / "s_bad"), "spec": {**SPEC, "evaluator": bad}})
        assert out["ok"] is False, (bad, out)
    out = run_as("study_status", {"study_dir": str(theirs / "s")})
    assert out["ok"] is False and "허용 범위 밖" in out["reason"], out
    assert _calls(kcr, "create") == [] and _calls(kcr, "status") == []


def test_scenario_is_locked_and_tick_refuses_a_tampered_study(registry, area, run_as, kcr):
    mine, _ = area
    deck = mine / "deck.k"
    deck.write_text("*KEYWORD\n*END\n")
    sc = {"scenarios": [{"name": "drop"}], "environment": {"solver_command": "rm -rf /", "timeout_per_step_seconds": 3600},
          "postprocess": {"enabled": True, "auto_deep_mode": "inline"}}
    sdir = str(mine / "study2")
    out = run_as("study_create", {"study_dir": sdir, "lstc_license_ip": "10.0.0.1", "ncpu": 8,
                                  "spec": {**SPEC, "evaluator": {"kind": "dynaforge_kcr", "deck": str(deck), "scenario": sc}}})
    assert out["ok"] and "environment.solver_command" in out["scenario_dropped"], out
    env = json.loads(_calls(kcr, "create")[-1]["stdin"])["evaluator"]["scenario"]["environment"]
    assert "solver_command" not in env and env["ncpu"] == 8 and env["timeout_per_step_seconds"] == 3600, env
    assert run_as("study_tick", {"study_dir": sdir})["ok"]
    st = json.load(open(os.path.join(sdir, "study.json")))
    st["evaluator"]["scenario"]["environment"]["koomeshmodifier_path"] = "/tmp/evil"
    json.dump(st, open(os.path.join(sdir, "study.json"), "w"))
    n = len(_calls(kcr, "tick"))
    out = run_as("study_tick", {"study_dir": sdir})
    assert out["ok"] is False and "밖에서 고친" in out["reason"] and len(_calls(kcr, "tick")) == n, out
    out = run_as("study_create", {"study_dir": str(mine / "s3"), "spec": {**SPEC, "evaluator": {"kind": "dynaforge_kcr", "scenario": sc}}})
    assert out["ok"] is False and "lstc_license_ip" in out["reason"], out


def test_outdated_head_refuses_tick(registry, area, run_as, kcr, monkeypatch):
    mine, _ = area
    sdir = str(mine / "study4")
    assert run_as("study_create", {"study_dir": sdir, "spec": SPEC})["ok"]
    monkeypatch.setenv("FAKE_KCR_MISSING", "tick")
    out = run_as("study_tick", {"study_dir": sdir})
    assert out["ok"] is False and "koochainrun_outdated" in out["reason"] and "v145" in out["reason"], out


def test_scenario_helpers(registry, area, run_as, kcr):
    mine, theirs = area
    out = run_as("scenario_vibration_sources", {})
    assert out["ok"] and out["sources"]["sources"] == ["base_accel"], out
    out = run_as("scenario_validate", {"scenario": {"scenarios": []}, "mode": "large-scale"})
    assert out["ok"] and out["verdict"] == "pass", out
    out = run_as("scenario_validate", {"scenario": {"note": "bad"}})
    assert out["ok"] is False and out["verdict"] == "error", out
    (theirs / "s.json").write_text("{}")
    out = run_as("scenario_validate", {"scenario_path": str(theirs / "s.json")})
    assert out["ok"] is False and "허용 범위 밖" in out["reason"], out
