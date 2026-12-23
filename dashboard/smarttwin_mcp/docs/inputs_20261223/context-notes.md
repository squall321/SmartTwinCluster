<!-- 입력 넣기 REST 작업 중 결정과 근거 -->
# 컨텍스트 노트 — 입력 넣기 REST (2026-12-23)

- 멀티파트 대신 날 바이트 — starlette 멀티파트는 수백 MB 를 호스트 임시 폴더에 한 번 쌓는다. 날 바이트는 사용자 폴더의 임시 파일에 바로 흘려 쓰며 해시·크기를 센다.
- 이름에 sha256 앞 12자 — 같은 이름 다른 내용이 서로 덮지 않고, 같은 내용은 다시 쓰지 않는다(전체 해시로 확인).
- 감사 DB(tools/_shared/audit)는 src 에서 닿지 않아 남기지 않았다 — 필요하면 다음 판.
- 결함: dev 유닛 PATH = venv/bin:/usr/local/slurm/bin:/usr/bin:/bin — apptainer(/usr/local/bin) 없음. result_* 는 12-03 부터 서비스에서 FileNotFoundError 였다(그때 live 확인이 PAT 거절에서 멈춰 못 봄).
  유닛을 고치지 않고 코드에서 host_env 로 보탠다(운영 유닛이 어떻든). v146 KooChainRun 의 apptainer 대체 길도 같은 env 를 물려받는다.
