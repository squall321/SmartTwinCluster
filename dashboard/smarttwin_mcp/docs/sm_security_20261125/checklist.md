<!-- SM 묶음 체크리스트 -->
# 체크리스트 — SM-04 → 01 → 02 → 03 (2026-11-25)

- [x] 접수·차례 회신(hwaxportal-71), SM 커밋 없음 확인
- [x] worktree `feat/sm-security-1125`
- [x] SM-04 backend jwt_middleware 순서·auth 칸, /api/me auth
- [x] SM-04 MCP caller_identity — kst_·auth==pat·금지 이름 + REST PatVerifier 도 auth==pat
- [x] SM-04 시험 — backend tests/test_sm04_pat_before_sso_off.py 5건(전체 56 통과) · MCP tests/test_sm04_caller_identity.py 8건(전체 352 통과, 실패 3 은 main 과 같은 카탈로그 밀림)
- [x] SM-04 반영(11-25 16:36 UTC) — main 89172f14 push, dashboard_backend → smarttwin-mcp 재시작. live 확인: /api/me 머리 없음 admin·auth sso_off, 틀린 kst_ 401, 비PAT Bearer 는 sso_off(MCP 가 거절). REST /api/v1/tools 비PAT·틀린 kst_ 401. 진짜 위임 PAT 로 이름 확인은 PAT 가 없어 못 함(시험으로 덮음)
- [x] SM-01 — train_pytorch_gpu·submit_distributed_train 1.1.0: 인자 직후 caller_name()+check_under(work_dir, work_roots), sbatch --comment=stmc:<호출자>, 감사 actor·registry extra.caller = 호출자. submit_lsdyna_remote 1.1.0 닫힘(local transport·거절, 1.0.0 위임도 같이). 시험 tests/test_sm01_sbatch_gates.py 8건, 전체 363 통과(실패 3 = 카탈로그 밀림, main 과 같음). 가지 커밋만(push 보류)
- [x] SM-02 — ToolMeta.read_only(기본 false) · catalog_search/describe/versions readOnlyHint true, catalog_run/reload false, 직접 도구는 meta read_only. read_only: true = echo·get_job_details·job_status·list_recent_jobs·recipe_list·smarttwin_capabilities·tool_result. 시험 tests/test_sm02_read_only_hint.py 2건
- [x] SM-03 — 유닛 예시 리포 경로 5곳(21·22·24·29행)→__APP_HOME__, 설치기 APP_HOME=${STMC_APP_HOME:-$SCRIPT_DIR}·HOME=서비스 계정 홈(옛 93-96행 엉뚱한 홈 대체 걷음), wheel SHA256SUMS(68개) git 에·설치기가 sha256sum -c(불일치면 rc 1). 확인: scratchpad 다른 경로에 풀어 venv 설치 성공·해시 변조 시 거절·치환 유닛에 자리표시 0
## 같은 판에 묶는 것(사용자 결정 11-27: B → E1 → C → A → D → E2, 전부 끝낸 뒤 한 번에 push — push 전 71 에 알림)
- [x] B — image_version_check 운영 결함: 점검 스크립트를 tools/_shared 에 바이트 사본, 도구는 env → 판 안 사본. 시험이 원본과 바이트 동일을 묶음(6건). 판 밖 경로를 쓰는 도구는 이것 하나뿐 확인
- [x] E1 — serve 의 http·streamable-http 를 stateless_http=True(fastmcp 3.3.1 은 run() 인자 — 생성자 아님). 서버→클라이언트 채널(elicitation·sampling·list_changed·roots) 사용 없음 확인. 직접 도구는 _DirectTool(Tool) — inputSchema = 카탈로그 args.schema($schema 만 뺌), 옛 {"args": {...}} 꼴도 풀어 받음, readOnlyHint 는 ToolAnnotations(camelCase). 시험 tests/test_e1_stateless_direct_schema.py 4건, 전체 369 통과
- [x] C — SH-01·02·04: shared_paths(UPLOAD_BASE·JOB_LOGS_DIR, 못 만들면 기동 실패), job_submit·app·lsdyna_submit·job_logs 연결, 시험 tests/test_sh_shared_paths.py 4건(backend 60 통과). SH-03 주석. SH-05: deploy_to_compute_node.sh 마운트 판정 test -d→mountpoint -q, Step 4.5 잡 폴더(/shared/jobs·logs 1777)·/data 마운트 확인 — gluster 설정 없어도 돎. SH-06: phase3_slurm.sh gv0→설정 volume_name(기본 shared_data), 진단 스크립트 셋의 「노드에 /mnt/gluster/logs 만들기」 안내를 바로잡음
- [x] A — KCR 새 명령 9개 도구(kcr_tools 공통·판 확인 koochainrun_outdated·dry_run 기본·감사, 시험 4건 — 실제 v141 바이너리로 health·manifest 인자 꼴 확인), 카탈로그 재생성(pyKooCAE 721fc9a·후처리 a42043b, kmm_rigid_drop_endtime, 설명에 판 경고 한 줄), unified_analyzer rc 3 = 경고 붙은 완료(smarttwin-tool 템플릿, 잡 0 으로 끝남, 시험 1건). 전체 377 중 실패 1(kooremapper 벤더 사본 — 사용자 결정 필요)
- [x] D — KS-AP3: job_status 에 state(queued·running·completed·failed·cancelled·unknown, 끝난 잡은 sacct)·slurm_states·runs_summary(덧붙임). 시험 7건. KS-AP2 = SH-01·02. KS-AP1: 코드 없음 — 운영이 계정을 정하면 그 계정 PAT 로 부르면 SM-04 판에서 그 이름으로 풀린다(감사 actor·작업 폴더 /data/single/<계정>). 한도는 계정이 정해지면 Slurm QOS/assoc 로
- [x] E2 — C6 표지 넷(23+1개, camelCase 시험)·C4 경계·R1 job_changes. P2(SDK 2.x)·C1·C7·R2 는 「할 차례」 — contract-answers.md
- [x] 반영(11-27 21:47 UTC, 사용자 결정 「전부 한 번에」, 71 에 먼저 알림) — main d93017a5 → 1309cddf fast-forward·push, main 트리의 10-25 미커밋 생성 파일 5개 정리, dashboard_backend → smarttwin-mcp 재시작(도구 184·문제 0), dev 템플릿 /data/templates/official/simulation/smarttwin-tool.yaml 갱신(백업 scratchpad). live: 세션 없이 tools/list 24·job_status inputSchema·표지 넷·job_stop destructive·PAT 없는 job_changes 거절·옛 args 꼴·REST 비PAT 401
- [ ] hwaxportal-71 에 착지 넷(push 해시·Drive·SIF sha256/캐시 열쇠·운영 수작업)

## 판 고정 (8차, 2026-11-30 hwaxportal-71)
- [x] (풀림 2026-11-30 — cae00 이 이번 주 업데이트 안 함, 71) KooSlurm main 을 1f6ff863 에 둔다 — cae00 이 SmartTwin MCP 1f6ff863 을 깔았다는 답(8차 편지함 12-01 글 4절 6번)이 올 때까지.
  운영은 헤드 사본을 git bundle 로 받아 그 사이 main 이 움직이면 글의 판과 어긋난다. 이 체크리스트 줄도 가지에만 두고 main 에 넣지 않는다.
  해제: 위 답을 71 이 전하면 이 줄을 체크하고, 쌓인 가지 커밋을 main 에 넣기 전에 71 에 알린다.
  업데이트 날이 정해지면 71 이 그 전에 다시 건다 — 그때 판으로 편지함을 고친다.
