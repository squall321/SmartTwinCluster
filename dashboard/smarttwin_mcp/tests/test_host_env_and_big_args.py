# 서비스 PATH 에 /usr/local/bin 이 없어도 바깥 명령(apptainer)을 찾는지, 도구 인자가 128 KiB 를 넘으면 깔끔하게 거절하는지
from __future__ import annotations

import sys
from pathlib import Path

from smarttwin_mcp.catalog import load_catalog
from smarttwin_mcp.runner import run as run_tool

TOOLS = Path(__file__).resolve().parent.parent / "tools"


def test_host_env_adds_standard_dirs(monkeypatch):
    sys.path.insert(0, str(TOOLS / "_shared"))
    try:
        import stmc_exec
    finally:
        sys.path.pop(0)
    monkeypatch.setenv("PATH", "/opt/venv/bin:/usr/bin")
    parts = stmc_exec.host_env()["PATH"].split(":")
    assert parts[:2] == ["/opt/venv/bin", "/usr/bin"] and "/usr/local/bin" in parts and parts.count("/usr/bin") == 1


def test_oversized_args_are_refused_cleanly():
    entry = load_catalog(TOOLS).resolve("echo")
    res = run_tool(entry, {"message": "가" * 60000})   # UTF-8 180 KB
    assert res.ok is False and res.parsed == {"ok": False, "reason": "args_too_large"} and "128 KiB" in res.stderr
