# 결과 질의 도구 시험 — result_brief·result_query·result_compare: 호출자 잡만, 브리프 폴더는 결과 폴더 안만, run 고르기, 판 낮음 거절
"""가짜 brief_query(STMC_BRIEF_QUERY)가 받은 인자를 적고 명령마다 JSON 을 낸다. FAKE_BQ_MISSING 이면 SIF 에
brief_query 가 없는 것처럼(No module) 끝난다. 가짜 backend·시험 사용자 영역은 conftest.py.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

FAKE = r'''#!/usr/bin/env python3
import json, os, sys
cmd, rest = sys.argv[1], sys.argv[2:]
with open(os.environ["FAKE_BQ_LOG"], "a") as f:
    f.write(json.dumps([cmd] + rest) + "\n")
if os.environ.get("FAKE_BQ_MISSING"):
    sys.stderr.write("/usr/bin/python3: No module named koo_deep_report.brief_query\n"); sys.exit(1)
if cmd == "part" and rest[1] == "99":
    print(json.dumps({"command": "part", "error": "파트 99 가 브리프에 없다"})); sys.exit(2)
ans = {"show": {"markdown": "# brief"}, "parts": [{"part_id": 1, "von_mises": 10.0}],
       "worst": [{"folder": f, "part_id": 1, "value": 10.0} for f in rest if not f.startswith("--") and f.startswith("/")],
       "compare": {"parts": [], "only_a": [], "only_b": []}}.get(cmd, {"cmd": cmd, "argv": rest})
print(json.dumps({"command": cmd, "answer": ans, "source": [{"file": "report.brief.json", "sha256": "x"}], "quality": ["Q-UNIT"]}))
'''
RUN_A, RUN_B = "Run_20261203_000001_aaaaaa", "Run_20261203_000002_bbbbbb"


@pytest.fixture
def bq(tmp_path, monkeypatch):
    fake = tmp_path / "brief_query"
    fake.write_text(FAKE)
    fake.chmod(0o755)
    log = tmp_path / "bq.log"
    monkeypatch.setenv("STMC_BRIEF_QUERY", str(fake))
    monkeypatch.setenv("FAKE_BQ_LOG", str(log))
    monkeypatch.delenv("FAKE_BQ_MISSING", raising=False)
    return lambda: [json.loads(l) for l in log.read_text().splitlines()] if log.exists() else []


def _job(reg, d: Path, jid: str, briefs=(RUN_A,), plain=(RUN_B,)) -> int:
    for r in briefs:
        rep = d / "output" / r / "Output" / "report"
        rep.mkdir(parents=True)
        (rep / "report.brief.json").write_text("{}")
    for r in plain:
        (d / "output" / r / "Output").mkdir(parents=True)
    return reg.record_submission(tool_name="fullangle_drop_simulation", work_dir=str(d), output_dir=str(d / "output"),
                                 project_name=d.name, slurm_job_ids=[jid])


def test_result_brief_summarises_the_job(registry, area, run_as, bq):
    mine, _ = area
    d = mine / "camp_960001"
    rid = _job(registry, d, "960001")
    out = run_as("result_brief", {"registry_id": rid})
    rep = str(d / "output" / RUN_A / "Output" / "report")
    assert out["ok"] and out["brief_dirs"] == 1 and out["runs"] == 2 and out["runs_without_brief"] == [RUN_B], out
    assert out["worst"]["von_mises"]["top"] == [{"folder": rep, "part_id": 1, "value": 10.0}], out
    assert "job_postprocess" in out["hint"], out
    assert [c[0] for c in bq()] == ["worst", "worst"] and bq()[1][-2:] == ["--by", "safety_factor"]

    out = run_as("result_brief", {"registry_id": rid, "run": RUN_A})
    assert out["ok"] and out["brief"] == "# brief" and out["parts"] == [{"part_id": 1, "von_mises": 10.0}], out
    assert out["report_dir"] == rep and out["quality"] == ["Q-UNIT"], out


def test_result_query_builds_the_command_and_reports_missing_values(registry, area, run_as, bq):
    mine, _ = area
    d = mine / "camp_960002"
    rid = _job(registry, d, "960002")
    rep = str(d / "output" / RUN_A / "Output" / "report")
    out = run_as("result_query", {"registry_id": rid, "command": "series", "part_id": 3, "quantity": "plastic_strain", "points": 48})
    assert out["ok"] and bq()[-1] == ["series", rep, "3", "--quantity", "plastic_strain", "--points", "48"], out
    out = run_as("result_query", {"registry_id": rid, "command": "part"})
    assert out["ok"] is False and "part_id" in out["reason"], out
    out = run_as("result_query", {"registry_id": rid, "command": "part", "part_id": 99})
    assert out["ok"] is False and "99" in out["error"], out


def test_result_compare_needs_both_jobs_to_be_the_callers(registry, area, run_as, bq):
    mine, theirs = area
    a = _job(registry, mine / "camp_960003", "960003")
    b = _job(registry, mine / "camp_960004", "960004")
    other = _job(registry, theirs / "camp_960005", "960005")
    out = run_as("result_compare", {"a": {"registry_id": a}, "b": {"registry_id": b}})
    assert out["ok"] and bq()[-1][0] == "compare" and len(bq()[-1]) == 3, out
    out = run_as("result_compare", {"a": {"registry_id": a}, "b": {"registry_id": other}})
    assert out["ok"] is False and "허용 범위 밖" in out["reason"], out


def test_briefs_outside_the_result_folder_and_dotdot_are_refused(registry, area, run_as, bq):
    mine, theirs = area
    d = mine / "camp_960006"
    rid = _job(registry, d, "960006", briefs=(), plain=(RUN_A,))
    foreign = theirs / "secret" / "report"
    foreign.mkdir(parents=True)
    (foreign / "report.brief.json").write_text("{}")
    os.symlink(foreign, d / "output" / RUN_A / "Output" / "report")  # 결과 폴더 밖을 가리키는 링크
    out = run_as("result_brief", {"registry_id": rid})
    assert out["ok"] and out["brief_dirs"] == 0 and out["runs_without_brief"] == [RUN_A], out
    out = run_as("result_query", {"registry_id": rid, "run": "../x", "command": "parts"})
    assert out["ok"] is False, out
    assert bq() == []


def test_outdated_postprocessor_is_reported(registry, area, run_as, bq, monkeypatch):
    mine, _ = area
    rid = _job(registry, mine / "camp_960007", "960007")
    monkeypatch.setenv("FAKE_BQ_MISSING", "1")
    out = run_as("result_query", {"registry_id": rid, "command": "events"})
    assert out["ok"] is False and "postprocessor_outdated" in out["reason"], out
