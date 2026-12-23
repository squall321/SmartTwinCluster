<!-- KooRemapper 정본(platform/core/kooremapper_core) 의 벤더링 사본 — 손대지 말고 동기화할 것 -->
# kooremapper_core (벤더링 사본)

remap_* 도구가 op 스키마·argv/config 생성에 쓰는 KooRemapper 정본의 **바이트 동일 사본**이다.
운영 헤드에는 KooRemapper 리포가 없어서 여기 둔다. 이 폴더 파일을 직접 고치지 말 것.

- 원본: `KooRemapper/platform/core/kooremapper_core/`. 파일마다 원본 커밋이 다르다(사용자 결정 2026-12-23) —
  작성기(argbuild·catalog)는 최신으로(새 바이너리의 엄격 읽기 — None 칸 빼기·소수부 0 실수를 정수로·줄 안 접기 — 와 옛 바이너리 둘 다에 맞게
  원본이 시험해 둠), op 목록(catalog_data)은 노드 SIF 의 KooRemapper 판에 고정한다(SIF 에 없는 op·인자가 도구에 뜨지 않게).

  | 파일 | 원본 커밋 |
  |---|---|
  | __init__.py | 44f16c9 |
  | catalog_data.json | 44f16c9 |
  | catalog.py | b8ebe613 |
  | argbuild.py | b8ebe613 |

  44f16c9 = 노드 SIF v119 의 KooRemapper cd07c327 소스(BUILD_INFO.txt 의 「소스 커밋」). b8ebe613 = 작성기 엄격 읽기 대응(12-14).
- 동기화: `git -C <KooRemapper> show <커밋>:platform/core/kooremapper_core/<파일> > <파일>` 로 가져오고 위 표를 고친다.
  catalog_data 를 바꿨으면 `tools/_gen/generate_smarttwin_tools.py` 재실행(remap_* 생성물 갱신). op 목록은 노드 SIF 를 다시 구운 뒤에 그 판의 소스 커밋으로 올린다.
- 시험: `tests/test_smarttwin_coverage.py::test_vendored_kooremapper_core_matches_source` 가 위 표의 커밋과 파일마다 바이트 비교한다(원본 리포 없으면 skip).
- 의존: PyYAML·jsonschema (서비스 venv 에 있음). AGENT_GUIDE §9.5 의 "stdlib only" 예외 — local transport 전용.
