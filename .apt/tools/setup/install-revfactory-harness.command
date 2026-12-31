#!/bin/bash
# Claude Code용 harness 설치 도우미 (Mac). Python 없이 Git만으로 설치합니다.
#
# 두 번 눌러 실행하면 이 파일이 들어 있는 프로젝트(.apt/tools/setup/의 세 단계 위 폴더)에 설치합니다.
# 터미널에서 실행할 때:
#   bash .apt/tools/setup/install-revfactory-harness.command [프로젝트 경로] [--yes]
#   --yes : 묻지 않고 설치합니다. AI 에이전트는 먼저 --yes 없이 실행해 사람에게 보여 주고,
#           사람이 설치하라고 답한 뒤에만 붙입니다.
#
# 준비물: Git
# 원본: https://github.com/revfactory/harness

REPO_URL="https://github.com/revfactory/harness.git"
# 원본 안의 스킬 폴더 → 프로젝트에 복사할 위치
SOURCES=("skills/harness" "skills/evolve")
DESTINATIONS=(".claude/skills/harness" ".claude/skills/harness-evolve")
USAGE="사용법: bash install-revfactory-harness.command [프로젝트 경로] [--yes]"

set -u
ARG_COUNT=$#
YES=0
TARGET_ARG=""

wait_enter() {
  # 사람이 터미널에서 실행했을 때(두 번 눌러 연 창 포함) 결과를 읽을 수 있게 기다립니다.
  if [ "$ARG_COUNT" -eq 0 ] && [ -t 0 ]; then read -r -p $'\n엔터를 누르면 끝납니다. ' _ || true; fi
}

stop() {
  # 안내 문구를 보여주고 설치를 멈춥니다.
  printf '\n%s\n' "$1" >&2
  wait_enter
  exit 1
}

for arg in "$@"; do
  case "$arg" in
    -h|--help) printf '%s\n' "$USAGE"; exit 0 ;;
    --yes) YES=1 ;;
    -*) stop "$USAGE" ;;
    *) [ -z "$TARGET_ARG" ] || stop "$USAGE"; TARGET_ARG=$arg ;;
  esac
done

# ① 준비물 점검
git --version >/dev/null 2>&1 || stop "Git이 필요합니다. 설치한 뒤 다시 실행하세요. (터미널에서 git --version 을 실행하면 설치 창이 뜰 수 있습니다.)"

# ② 설치할 폴더 확인 (경로를 안 주면 이 파일이 들어 있는 프로젝트)
HERE=$(cd "$(dirname "$0")" && pwd -P)
if [ -n "$TARGET_ARG" ]; then
  TARGET=$(cd "$TARGET_ARG" 2>/dev/null && pwd -P) || stop "폴더를 찾을 수 없습니다: $TARGET_ARG"
elif [[ "$HERE" == */.apt/tools/setup ]]; then
  TARGET=$(cd "$HERE/../../.." && pwd -P)
else
  TARGET=$(pwd -P)
fi

# ③ 이미 설치돼 있으면 덮어쓰지 않고 멈춤
for destination in "${DESTINATIONS[@]}"; do
  if [ -e "$TARGET/$destination" ]; then
    stop "이미 있습니다: $destination
다시 설치하려면 기존 폴더를 프로젝트 밖에 보관한 뒤 실행하세요. 프로젝트는 변경되지 않았습니다."
  fi
done

# ④ CLAUDE.md 점검: 공통 지침을 불러오는 한 줄이 있는지 살핍니다.
#    하네스가 나중에 CLAUDE.md를 만들어도 AGENTS.md가 계속 읽히도록 미리 연결해 둡니다.
MAKE_CLAUDE_MD=0
MISSING_IMPORT=0
if [ -e "$TARGET/AGENTS.md" ] && [ ! -e "$TARGET/CLAUDE.md" ]; then MAKE_CLAUDE_MD=1; fi
if [ -e "$TARGET/AGENTS.md" ] && [ -f "$TARGET/CLAUDE.md" ] && ! grep -Eq '^[[:space:]]*@(\./)?AGENTS\.md[[:space:]]*$' "$TARGET/CLAUDE.md"; then MISSING_IMPORT=1; fi

# ⑤ 할 일 미리 보여주고 확인 (y 외에는 모두 취소)
printf '\n설치 대상 프로젝트: %s\n\n' "$TARGET"
for destination in "${DESTINATIONS[@]}"; do
  printf '  복사할 스킬  : %s\n' "$destination"
done
if [ "$MAKE_CLAUDE_MD" -eq 1 ]; then
  printf '  새로 만들 파일: CLAUDE.md  (내용: @AGENTS.md → 기존 AGENTS.md를 계속 읽게 함)\n'
fi
if [ "$MISSING_IMPORT" -eq 1 ]; then
  printf '\n  주의: CLAUDE.md에서 공통 지침을 불러오는 줄을 찾지 못했습니다.\n'
  printf '        설치 후 CLAUDE.md 맨 위에 @AGENTS.md 한 줄을 직접 추가하세요.\n'
fi
if [ "$YES" -eq 1 ]; then
  reply=y
  printf '\n--yes: 묻지 않고 설치합니다.\n'
elif ! read -r -p $'\n설치를 진행할까요? [y/N] ' reply; then
  reply=""
  printf '\n'
fi
if [ "$reply" != "y" ] && [ "$reply" != "Y" ]; then
  printf '\n설치를 취소했습니다.\n'
  if [ ! -t 0 ] && [ "$YES" -eq 0 ]; then
    printf '터미널이 아닌 곳에서 실행되어 묻지 못했습니다. AI 에이전트라면 여기서 멈추고 위 내용을 사람에게 보여 주세요. 설치해 달라는 처음 요청은 이 물음의 답이 아닙니다. 이 내용을 본 사람이 설치하라고 답한 뒤에만 --yes를 붙여 다시 실행하세요.\n'
  fi
  wait_enter
  exit 0
fi

# ⑥ 임시 폴더에 원본을 받아 스킬을 복사. 끝나면(성공·취소·오류 모두) 임시 폴더를 지웁니다.
TEMP_ROOT=${TMPDIR:-/tmp}
TEMP_DIR=$(mktemp -d "${TEMP_ROOT%/}/harness-XXXXXX") || stop "임시 폴더를 만들지 못했습니다. 프로젝트는 변경되지 않았습니다."
trap 'rm -rf "$TEMP_DIR"' EXIT
SOURCE="$TEMP_DIR/harness"
COPY_HINT="AI 에이전트가 실행했다면, 에이전트의 샌드박스가 .claude 폴더에 쓰는 것을 막았을 수 있습니다. 이 파일을 터미널에서 직접 실행하세요."
git clone --depth 1 -c core.autocrlf=false "$REPO_URL" "$SOURCE" || stop "원본 다운로드에 실패했습니다. 프로젝트는 변경되지 않았습니다."
printf '\n받은 원본 버전: %s\n' "$(git -C "$SOURCE" log -1 --format='%h (%cd)' --date=short 2>/dev/null)"
for origin in "${SOURCES[@]}"; do
  [ -f "$SOURCE/$origin/SKILL.md" ] || stop "원본에 $origin/SKILL.md 가 없습니다. 원본의 구성이 바뀐 것 같습니다. 프로젝트는 변경되지 않았습니다."
done
mkdir -p "$TARGET/.claude/skills" || stop "파일을 복사하지 못했습니다: $TARGET/.claude/skills
$COPY_HINT"
i=0
while [ $i -lt ${#SOURCES[@]} ]; do
  cp -R "$SOURCE/${SOURCES[$i]}" "$TARGET/${DESTINATIONS[$i]}" || stop "파일을 복사하지 못했습니다: ${DESTINATIONS[$i]}
$COPY_HINT"
  i=$((i + 1))
done
if [ "$MAKE_CLAUDE_MD" -eq 1 ]; then
  printf '@AGENTS.md\n' > "$TARGET/CLAUDE.md" || stop "파일을 복사하지 못했습니다: CLAUDE.md"
fi

# ⑦ 확인: 복사한 스킬마다 SKILL.md가 있는지
for destination in "${DESTINATIONS[@]}"; do
  [ -f "$TARGET/$destination/SKILL.md" ] || stop "설치는 되었지만 확인에 실패했습니다: $destination/SKILL.md 가 없습니다."
done

# ⑧ 완료
printf '\n설치가 완료되었습니다: %s\n' "$TARGET"
printf "이 프로젝트에서 Claude Code를 새로 시작하고 '하네스 구성해줘'라고 요청하세요.\n"
wait_enter
