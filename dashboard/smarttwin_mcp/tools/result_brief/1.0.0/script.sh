#!/usr/bin/env bash
# result_brief — 잡의 deep 결과 브리프 요약 — 가장 나쁜 파트 순위·브리프 없는 런, run 을 주면 그 런의 브리프와 파트 표
set -euo pipefail
export SHARED_DIR="$(cd "$(dirname "$0")"/../../_shared && pwd)"
python3 - <<'PY'
import os, re, sys
sys.path.insert(0, os.environ["SHARED_DIR"])
import brief_tools as B


def go(args, user):
    root = B.job_output(args, user)
    dirs, truncated = B.brief_dirs(root)
    if args.get("run"):
        d = B.pick(root, dirs, args["run"])
        show, parts = B.query("show", d), B.query("parts", d)
        ok = show["ok"] and parts["ok"]
        B.out({"ok": ok, "report_dir": d, "brief": (show.get("answer") or {}).get("markdown") if show["ok"] else None,
               "parts": parts.get("answer"), "source": parts.get("source") or show.get("source"),
               "quality": parts.get("quality"), "error": None if ok else (show.get("error") or parts.get("error"))},
              0 if ok else 1)
    runs = sorted(n for n in os.listdir(root) if re.fullmatch(r"Run_[A-Za-z0-9_]+", n) and os.path.isdir(os.path.join(root, n)))
    tops = {os.path.relpath(d, os.path.realpath(root)).split(os.sep)[0] for d in dirs}
    without = [r for r in runs if r not in tops]
    top = int(args.get("top", 10))
    worst = {}
    for by in ("von_mises", "safety_factor"):
        if not dirs:
            break
        q = B.query("worst", *dirs, "--by", by)
        ans = q.get("answer")
        worst[by] = {"ok": q["ok"], "top": ans[:top] if isinstance(ans, list) else ans,
                     "total": len(ans) if isinstance(ans, list) else None, "error": q.get("error")}
    B.out({"ok": True, "output_dir": root, "brief_dirs": len(dirs), "brief_dirs_truncated": truncated,
           "runs": len(runs), "runs_with_brief": len(runs) - len(without), "runs_without_brief": without[:200],
           "runs_without_brief_truncated": len(without) > 200, "worst": worst,
           "hint": ("브리프 없는 런은 job_postprocess(mode=deep, 후처리 v57 이상)로 다시 만들어야 질의할 수 있다"
                    if without or not dirs else None)})


B.main(go)
PY
