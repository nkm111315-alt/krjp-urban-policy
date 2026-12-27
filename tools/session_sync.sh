#!/bin/sh
# Claude 세션이 열릴 때 main의 최신 내용을 받는다(.claude/settings.json의 SessionStart).
# 저장하지 않은 수정은 건드리지 않고, 실패해도 세션을 막지 않는다. 출력은 Claude에게 전달된다.
[ "$CLAUDE_CODE_REMOTE" = "true" ] && exit 0
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0
[ "$(git branch --show-current 2>/dev/null)" = "main" ] || exit 0
export GIT_TERMINAL_PROMPT=0 GCM_INTERACTIVE=never

if ! git fetch -q origin main 2>/dev/null; then
  echo "[동기화] GitHub에 연결하지 못해 최신 내용을 확인하지 못했습니다. 고치기 전에 git pull을 다시 시도하세요."
  exit 0
fi
behind=$(git rev-list --count HEAD..origin/main)
ahead=$(git rev-list --count origin/main..HEAD)
if [ "$behind" -gt 0 ]; then
  if git merge -q --ff-only origin/main >/dev/null 2>&1; then
    echo "[동기화] GitHub에서 새 커밋 ${behind}개를 받았습니다."
  else
    echo "[동기화] 새 커밋 ${behind}개를 자동으로 받지 못했습니다(이 기기의 수정과 겹치거나 갈라짐). 고치기 전에 git status를 보고 합치세요."
  fi
fi
[ "$ahead" -gt 0 ] && echo "[동기화] 이 기기에만 있는 커밋이 ${ahead}개 있습니다. 다른 기기에서 보려면 푸시해야 합니다."
[ -n "$(git status --porcelain)" ] && echo "[동기화] 이 기기에 아직 커밋하지 않은 수정이 있습니다."
exit 0
