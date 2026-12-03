<!-- 결과 질의 도구 셋(result_brief·result_query·result_compare) 계획 — KooD3plotReader brief_query 를 읽기 전용으로 감싼다 -->
# 계획 — 결과 질의 도구 셋 (2026-12-03)

요청: kood3plotreader-bf 제안서 `KooD3plotReader/docs/ai_readable_results_2026-11/mcp-tools-proposal.md`(§2 고친 안 — 잡으로만 폴더 찾기).
사용자 결정(12-03): 이 세션이 지금 짓고, v57 실제 SIF 로 확인한 뒤 올린다. 읽기 전용만(KooD3plotReader 쪽 사용자 결정 11-28).

- 후처리 SIF 의 `python3 -m koo_deep_report.brief_query <명령>`(v57~) — stdout JSON 하나, rc 0 답 · rc 2 없음.
- 잡은 find_owned_job(호출자 영역). report.brief.json 은 output_dir 아래 깊이 5 까지, realpath 가 output_dir 안인 것만.
- run: output_dir 상대 경로 또는 Run 폴더 이름. 하나로 안 정해지면 후보 목록.
- SIF 에 brief_query 가 없으면(운영 Post v53) postprocessor_outdated.
- 도구: result_brief(직접, 잡 요약·worst 순위·브리프 없는 런 / run 이면 show+parts), result_query(parts·part·series·events), result_compare(a·b 각각 잡+run).
