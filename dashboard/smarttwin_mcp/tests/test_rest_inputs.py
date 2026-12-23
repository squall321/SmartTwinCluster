# POST /api/v1/inputs 시험 — 날 바이트를 호출자 입력 영역에 원자적으로, sha256·크기 위끝·이름·사용자 검사, 같은 내용 다시 쓰지 않기
"""허브가 DynaForge 덱·StepForge 기저를 그 사람 명의로 넣는 길(포털 요청 12-23, 사용자 결정 12-23). 가짜 PAT 확인기는 시험 안에."""
from __future__ import annotations

import hashlib
import os
from pathlib import Path

import pytest
from starlette.testclient import TestClient

from smarttwin_mcp.server import build_server

TOOLS = Path(__file__).resolve().parent.parent / "tools"
WHO = {"Bearer kst_alice": {"username": "alice", "auth": "pat"}, "Bearer kst_root": {"username": "root", "auth": "pat"}}


def _verifier(header: str):
    return (200, WHO[header]) if header in WHO else (401, None)


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("STMC_INPUT_ROOT", str(tmp_path))
    monkeypatch.setenv("STMC_INPUT_MAX_BYTES", "1000")
    with TestClient(build_server(TOOLS, rest_verifier=_verifier).http_app()) as c:
        yield c, tmp_path


def _put(c, body: bytes, name="deck.k", sha=None, token="kst_alice"):
    sha = sha or hashlib.sha256(body).hexdigest()
    h = {"Content-Type": "application/octet-stream", **({"Authorization": f"Bearer {token}"} if token else {})}
    return c.post(f"/api/v1/inputs?name={name}&sha256={sha}", content=body, headers=h)


def test_upload_lands_in_the_callers_input_area_and_dedupes(client):
    c, root = client
    body = b"*KEYWORD\n*END\n"
    sha = hashlib.sha256(body).hexdigest()
    r = _put(c, body)
    assert r.status_code == 200, r.text
    out = r.json()
    want = root / "alice" / "inputs" / f"{sha[:12]}_deck.k"
    assert out == {"ok": True, "path": str(want), "sha256": sha, "bytes": len(body), "deduplicated": False}
    assert want.read_bytes() == body and oct(want.stat().st_mode & 0o777) == "0o644"
    r = _put(c, body)
    assert r.json()["deduplicated"] is True and r.json()["path"] == str(want)


def test_bad_hash_size_name_and_callers_are_refused_without_leftovers(client):
    c, root = client
    assert _put(c, b"abc", sha="0" * 64).status_code == 400
    assert _put(c, b"x" * 1001).status_code == 413
    assert _put(c, b"abc", name="../evil").status_code in (400, 404)
    assert _put(c, b"abc", name=".hidden").status_code == 400
    assert _put(c, b"abc", token=None).status_code == 401
    assert _put(c, b"abc", token="kst_root").status_code == 403
    inputs = root / "alice" / "inputs"
    assert not inputs.exists() or list(inputs.iterdir()) == [], list(inputs.iterdir())


def test_openapi_lists_the_inputs_route(client):
    c, _ = client
    spec = c.get("/api/v1/openapi.json").json()
    assert "post" in spec["paths"]["/v1/inputs"]
