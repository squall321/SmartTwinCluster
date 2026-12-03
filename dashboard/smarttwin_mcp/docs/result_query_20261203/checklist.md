<!-- 결과 질의 도구 셋 체크리스트 -->
# 체크리스트 — 결과 질의 도구 셋 (2026-12-03)

- [x] 제안서·v57 SIF 확인(parts rc 0·없는 파트 rc 2·명령별 플래그)
- [x] _shared/brief_tools.py · 도구 셋(result_brief 직접, result_query·result_compare 카탈로그, 셋 다 read_only)
- [x] 시험 tests/test_result_query_tools.py 5건 — 소유권·결과 폴더 밖 링크 거절·run 고르기·'..'·outdated·rc 2. 전체 391 통과
- [x] 실제 v57 SIF(f44f44b)로 확인 — 브리프 폴더 5, run 후보 목록, worst·series·compare·show rc 0, 없는 파트 rc 2(공통 모듈 함수 직접 — PAT 없어 도구 경유 실호출은 못 함)
- [ ] 전체 시험·린트 → main(71 에 먼저 알림)·push·재시작 → kood3plotreader-bf·71 에 알림
