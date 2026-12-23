<!-- 입력 넣기 REST(POST /api/v1/inputs)·서비스 PATH apptainer 결함·큰 인자 거절 계획 -->
# 계획 — 입력 넣기 REST (2026-12-23)

요청: 포털(허브) — DynaForge 덱·StepForge 기저(수백 MB)를 그 사람의 입력 영역에 서버끼리 넣는 길. 사용자 결정(12-23): 지금 짓기.

- `POST /api/v1/inputs?name=<파일 이름>&sha256=<16진 64자>`, 본문은 날 바이트. 같은 PAT(위임)로 호출자 확인.
- `<STMC_INPUT_ROOT 기본 /data/single>/<사용자>/inputs/<sha256 앞 12자>_<name>` 에 임시 파일 → os.replace(원자적), 0644.
- sha256 다르면 400, 위끝(STMC_INPUT_MAX_BYTES 기본 2 GiB) 넘으면 413, 같은 내용 있으면 다시 쓰지 않음(deduplicated), 사람 아닌 이름 403.
- nginx: 리포 운영 설정에 `/smarttwin-api/` → `127.0.0.1:5013/api/`(버퍼링 없음·2G). dev 실제 nginx 는 사용자 확인 뒤.
- 덧붙여: 서비스 PATH 에 /usr/local/bin 이 없어 result_* 가 apptainer 를 못 찾던 결함(host_env), 인자 128 KiB 넘으면 서버 오류 대신 args_too_large.
