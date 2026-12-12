<!-- 결과 질의 도구 셋 작업 중 결정과 근거 -->
# 컨텍스트 노트 — 결과 질의 도구 셋 (2026-12-03)

- 경로 인자를 받지 않는다(제안 정정) — report_dir 를 직접 받으면 호출자 본인 잡 확인을 건너뛰어 남의 결과를 읽는다.
- brief_query 는 MCP 호스트(헤드)에서 apptainer 로 바로 돈다(0.2초, 읽기만). 잡으로 내지 않는다.
- 시험용으로 STMC_BRIEF_QUERY(명령 앞부분)를 env 로 바꿀 수 있다. 운영은 기본(apptainer exec … SmartTwinPostprocessor.sif python3 -m koo_deep_report.brief_query).
- 실패 1건 새로: test_every_koochainrun_command_has_a_tool — pyKooCAE 개발 소스(dae4db46, v143 준비)에 KooChainRun 새 명령 4개(finish-step·list-vibration-sources·
  suggest-circuits·validate-scenario). 아직 굽지 않은 판이라 이번 일 범위 밖 — 판이 나오면 KCR_COMMAND_TOOLS 와 도구를 정할 것.
- 12-12 사용자 결정: result_query·result_compare 도 직접 노출 — catalog_run 은 게이트웨이 판정이 쓰기라 웹 챗 확인 카드·심의 좌석 막힘(71). tools/list 25 → 27.
- 후처리 v59~(현재 dev 7b5e6ff): 탄성·강체 파트 ε_p 가 null + Q-NO-PLASTIC. 도구는 답을 그대로 실어 나르고 숫자로 정렬·포맷하지 않는다 — deep_e7(24파트 탄성)로 parts·part·worst 확인.
