<!-- 결과 질의 도구 셋 작업 중 결정과 근거 -->
# 컨텍스트 노트 — 결과 질의 도구 셋 (2026-12-03)

- 경로 인자를 받지 않는다(제안 정정) — report_dir 를 직접 받으면 호출자 본인 잡 확인을 건너뛰어 남의 결과를 읽는다.
- brief_query 는 MCP 호스트(헤드)에서 apptainer 로 바로 돈다(0.2초, 읽기만). 잡으로 내지 않는다.
- 시험용으로 STMC_BRIEF_QUERY(명령 앞부분)를 env 로 바꿀 수 있다. 운영은 기본(apptainer exec … SmartTwinPostprocessor.sif python3 -m koo_deep_report.brief_query).
- 실패 1건 새로: test_every_koochainrun_command_has_a_tool — pyKooCAE 개발 소스(dae4db46, v143 준비)에 KooChainRun 새 명령 4개(finish-step·list-vibration-sources·
  suggest-circuits·validate-scenario). 아직 굽지 않은 판이라 이번 일 범위 밖 — 판이 나오면 KCR_COMMAND_TOOLS 와 도구를 정할 것.
