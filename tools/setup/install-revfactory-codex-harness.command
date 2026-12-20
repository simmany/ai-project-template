#!/bin/bash
# codex-harness 설치 도우미 (Mac).
#
# Codex용 하네스는 설치할 때와 쓸 때 모두 Python 3.11 이상이 필요합니다(원본의 설치기와 도우미 스크립트).
# 그래서 이 파일은 Python 3.11 이상이나 uv를 찾아, 같은 폴더의 install-revfactory-codex-harness.py를 실행합니다.
# 둘 다 없으면 설치 방법을 알려 주고 멈춥니다(프로젝트는 바꾸지 않습니다).
#
# 두 번 눌러 실행하면 이 파일이 들어 있는 프로젝트(tools/setup/의 두 단계 위 폴더)에 설치합니다.
# 터미널에서 실행할 때:
#   bash tools/setup/install-revfactory-codex-harness.command [프로젝트 경로] [--yes]
#   --yes : 묻지 않고 설치합니다. AI 에이전트는 먼저 --yes 없이 실행해 사람에게 보여 주고,
#           사람이 설치하라고 답한 뒤에만 붙입니다.
#
# 준비물: Git, Python 3.11 이상 또는 uv
# 원본: https://github.com/revfactory/codex-harness

USAGE="사용법: bash install-revfactory-codex-harness.command [프로젝트 경로] [--yes]"

set -u
YES=""
TARGET_ARG=""

wait_enter() {
  # 사람이 터미널에서 실행했을 때(두 번 눌러 연 창 포함) 결과를 읽을 수 있게 기다립니다.
  if [ -t 0 ]; then read -r -p $'\n엔터를 누르면 끝납니다. ' _ || true; fi
}

stop() {
  printf '\n%s\n' "$1" >&2
  wait_enter
  exit 1
}

for arg in "$@"; do
  case "$arg" in
    --yes) YES="--yes" ;;
    -*) stop "$USAGE" ;;
    *) [ -z "$TARGET_ARG" ] || stop "$USAGE"; TARGET_ARG=$arg ;;
  esac
done

HERE=$(cd "$(dirname "$0")" && pwd -P)
PY_FILE="$HERE/install-revfactory-codex-harness.py"
[ -f "$PY_FILE" ] || stop "같은 폴더에 install-revfactory-codex-harness.py가 없습니다: $HERE"

# 설치할 폴더 (경로를 안 주면 이 파일이 들어 있는 프로젝트)
if [ -n "$TARGET_ARG" ]; then
  TARGET=$(cd "$TARGET_ARG" 2>/dev/null && pwd -P) || stop "폴더를 찾을 수 없습니다: $TARGET_ARG"
elif [ "$(basename "$HERE")" = "setup" ] && [ "$(basename "$(dirname "$HERE")")" = "tools" ]; then
  TARGET=$(cd "$HERE/../.." && pwd -P)
else
  TARGET=$HERE
fi

# ① Python 3.11 이상 찾기 (Xcode 도구가 없으면 /usr/bin/python3은 설치 창을 띄우므로 건너뜁니다)
PYTHON=""
for candidate in python3.14 python3.13 python3.12 python3.11 /opt/homebrew/bin/python3 /usr/local/bin/python3 python3; do
  path=$(command -v "$candidate" 2>/dev/null) || continue
  if [ "$path" = /usr/bin/python3 ] && ! xcode-select -p >/dev/null 2>&1; then continue; fi
  if "$path" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' >/dev/null 2>&1; then
    PYTHON=$path
    break
  fi
done

# ② 없으면 uv 찾기 (uv는 맞는 Python이 없으면 받아서 씁니다)
UV=""
if [ -z "$PYTHON" ]; then
  for candidate in uv "$HOME/.local/bin/uv" "$HOME/.cargo/bin/uv"; do
    path=$(command -v "$candidate" 2>/dev/null) || continue
    UV=$path
    break
  done
fi

# ③ 실행
if [ -n "$PYTHON" ]; then
  printf 'Python: %s\n' "$PYTHON"
  "$PYTHON" "$PY_FILE" "$TARGET" $YES
  code=$?
elif [ -n "$UV" ]; then
  printf 'uv: %s\n' "$UV"
  "$UV" run --python '>=3.11' "$PY_FILE" "$TARGET" $YES
  code=$?
else
  stop "Python 3.11 이상이나 uv가 필요합니다. 프로젝트는 변경되지 않았습니다.
Codex용 하네스는 쓰는 동안에도 Python 3.11 이상으로 도우미 스크립트를 실행합니다.
설치 방법(둘 중 하나):
  1) uv:     curl -LsSf https://astral.sh/uv/install.sh | sh   (설치한 뒤 이 파일을 다시 실행)
  2) Python: https://www.python.org/downloads/ 에서 받아 설치"
fi

# ④ 참고: 하네스의 도우미 스크립트는 python3 이라는 이름으로 실행됩니다.
if [ "$code" -eq 0 ] && [ -n "$YES$(tty -s && echo t)" ]; then
  path=$(command -v python3 2>/dev/null)
  if [ -n "$path" ] && { [ "$path" != /usr/bin/python3 ] || xcode-select -p >/dev/null 2>&1; } \
     && ! "$path" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' >/dev/null 2>&1; then
    printf '\n참고: 이 컴퓨터의 python3(%s)은 3.11보다 낮습니다.\n' "$("$path" --version 2>&1)"
    printf '      Codex용 하네스의 도우미 스크립트(python3 .agents/skills/harness/scripts/...)가 실패할 수 있습니다.\n'
  fi
fi
wait_enter
exit $code
