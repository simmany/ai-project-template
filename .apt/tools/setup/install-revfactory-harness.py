# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Claude Code용 harness 설치 도우미 (Windows · Mac 공통)

설치할 프로젝트 폴더에서 터미널을 열고 실행하세요.
  Windows : py .apt\\tools\\setup\\install-revfactory-harness.py
  Mac     : python3 .apt/tools/setup/install-revfactory-harness.py
  uv      : uv run .apt/tools/setup/install-revfactory-harness.py   (맞는 Python이 없으면 uv가 받아 씁니다)
  이 파일이 프로젝트의 .apt/tools/setup/ 안에 있으면 그 프로젝트에 설치합니다.
  다른 폴더에 설치하려면 끝에 경로를 붙이세요: ... install-revfactory-harness.py C:\\Projects\\abc
  묻지 않고 설치하려면 --yes를 붙이세요. AI 에이전트는 먼저 --yes 없이 실행해 사람에게 보여 주고, 사람이 설치하라고 답한 뒤에만 붙입니다.

준비물: Git, Python 3.10 이상
원본: https://github.com/revfactory/harness
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_URL = "https://github.com/revfactory/harness.git"
USAGE = "사용법: py install-revfactory-harness.py [프로젝트 경로] [--yes]"

# 원본 안의 스킬 폴더 → 프로젝트에 복사할 위치
SKILLS = {
    "skills/harness": ".claude/skills/harness",
    "skills/evolve": ".claude/skills/harness-evolve",
}


def stop(message):
    """안내 문구를 보여주고 설치를 멈춥니다."""
    print(f"\n{message}", file=sys.stderr)
    sys.exit(1)


def main():
    # 출력 순서를 맞추고, 한글을 쓸 수 없는 출력(영문 Windows에서 출력을 넘겨받을 때 등)에서는 UTF-8로 내보냅니다.
    for stream in (sys.stdout, sys.stderr):
        try:
            "한글".encode(stream.encoding)
            stream.reconfigure(line_buffering=True, errors="replace")
        except (UnicodeError, LookupError, TypeError):
            stream.reconfigure(line_buffering=True, encoding="utf-8", errors="replace")

    if "-h" in sys.argv[1:] or "--help" in sys.argv[1:]:
        print(__doc__)
        return

    # ① 준비물 점검
    if sys.version_info < (3, 10):
        stop("Python 3.10 이상이 필요합니다.")
    if shutil.which("git") is None:
        stop("Git이 필요합니다.")

    # ② 설치할 폴더 확인 (경로를 안 주면 이 파일이 들어 있는 프로젝트, 그 밖에는 지금 터미널이 있는 폴더)
    yes = "--yes" in sys.argv[1:]
    args = [a for a in sys.argv[1:] if a != "--yes"]
    if len(args) > 1 or any(a.startswith("-") for a in args):
        stop(USAGE)
    here = Path(__file__).resolve().parent
    default = here.parents[2] if here.parts[-3:] == (".apt", "tools", "setup") else Path(".")
    target = Path(args[0] if args else default).expanduser().resolve()
    if not target.is_dir():
        stop(f"폴더를 찾을 수 없습니다: {target}")

    # ③ 이미 설치돼 있으면 덮어쓰지 않고 멈춤
    for destination in SKILLS.values():
        if (target / destination).exists():
            stop(f"이미 있습니다: {destination}\n다시 설치하려면 기존 폴더를 프로젝트 밖에 보관한 뒤 실행하세요. 프로젝트는 변경되지 않았습니다.")

    # ④ CLAUDE.md 점검: 공통 지침을 불러오는 한 줄이 있는지 살핍니다.
    #    하네스가 나중에 CLAUDE.md를 만들어도 AGENTS.md가 계속 읽히도록 미리 연결해 둡니다.
    agents_md = target / "AGENTS.md"
    claude_md = target / "CLAUDE.md"
    make_claude_md = agents_md.exists() and not claude_md.exists()
    missing_import = (agents_md.exists() and claude_md.exists()
                      and not any(line.strip() in ("@AGENTS.md", "@./AGENTS.md")
                                  for line in claude_md.read_text(encoding="utf-8-sig", errors="ignore").splitlines()))

    # ⑤ 할 일 미리 보여주고 확인 (y 외에는 모두 취소)
    print(f"\n설치 대상 프로젝트: {target}\n")
    for destination in SKILLS.values():
        print(f"  복사할 스킬  : {destination}")
    if make_claude_md:
        print("  새로 만들 파일: CLAUDE.md  (내용: @AGENTS.md → 기존 AGENTS.md를 계속 읽게 함)")
    if missing_import:
        print("\n  주의: CLAUDE.md에서 공통 지침을 불러오는 줄을 찾지 못했습니다.")
        print("        설치 후 CLAUDE.md 맨 위에 @AGENTS.md 한 줄을 직접 추가하세요.")
    try:
        reply = "y" if yes else input("\n설치를 진행할까요? [y/N] ")
    except EOFError:
        reply = ""
        print("\n(터미널이 아닌 곳에서 실행되어 묻지 못했습니다. AI 에이전트라면 여기서 멈추고 위 내용을 사람에게 보여 주세요. 설치해 달라는 처음 요청은 이 물음의 답이 아닙니다. 이 내용을 본 사람이 설치하라고 답한 뒤에만 --yes를 붙여 다시 실행하세요.)")
    if reply.strip().lower() != "y":
        print("\n설치를 취소했습니다.")
        return

    # ⑥ 임시 폴더에 원본을 받아 스킬을 복사. with 블록이 끝나면 임시 폴더는 자동으로 지워집니다.
    with tempfile.TemporaryDirectory(prefix="harness-", ignore_cleanup_errors=True) as temp:
        source = Path(temp) / "harness"
        result = subprocess.run(["git", "clone", "--depth", "1", "-c", "core.autocrlf=false", REPO_URL, str(source)])
        if result.returncode != 0:
            stop("원본 다운로드에 실패했습니다. 프로젝트는 변경되지 않았습니다.")
        version = subprocess.run(["git", "-C", str(source), "log", "-1", "--format=%h (%cd)", "--date=short"],
                                 capture_output=True, text=True).stdout.strip()
        print(f"\n받은 원본 버전: {version}")
        for origin in SKILLS:
            if not (source / origin / "SKILL.md").is_file():
                stop(f"원본에 {origin}/SKILL.md 가 없습니다. 원본의 구성이 바뀐 것 같습니다. 프로젝트는 변경되지 않았습니다.")
        try:
            for origin, destination in SKILLS.items():
                shutil.copytree(source / origin, target / destination)
            if make_claude_md:
                claude_md.write_text("@AGENTS.md\n", encoding="utf-8")
        except OSError as error:
            stop(f"파일을 복사하지 못했습니다: {error}\nAI 에이전트가 실행했다면, 에이전트의 샌드박스가 .claude 폴더에 쓰는 것을 막았을 수 있습니다. 이 파일을 터미널에서 직접 실행하세요.")

    # ⑦ 확인: 복사한 스킬마다 SKILL.md가 있는지
    for destination in SKILLS.values():
        if not (target / destination / "SKILL.md").is_file():
            stop(f"설치는 되었지만 확인에 실패했습니다: {destination}/SKILL.md 가 없습니다.")

    # ⑧ 완료
    print(f"\n설치가 완료되었습니다: {target}")
    print("이 프로젝트에서 Claude Code를 새로 시작하고 '하네스 구성해줘'라고 요청하세요.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n설치를 중단했습니다.")
        sys.exit(130)
