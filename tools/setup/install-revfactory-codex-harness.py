# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""codex-harness 설치 도우미 (Windows · Mac · Linux 공통)

설치할 프로젝트 폴더에서 터미널을 열고 실행하세요.
  Windows : py tools\\setup\\install-revfactory-codex-harness.py
  Mac     : python3 tools/setup/install-revfactory-codex-harness.py
  uv      : uv run tools/setup/install-revfactory-codex-harness.py   (맞는 Python이 없으면 uv가 받아 씁니다)
  이 파일이 프로젝트의 tools/setup/ 안에 있으면 그 프로젝트에 설치합니다.
  다른 폴더에 설치하려면 끝에 경로를 붙이세요: ... install-revfactory-codex-harness.py C:\\Projects\\abc
  묻지 않고 설치하려면 --yes를 붙이세요. AI 에이전트는 먼저 --yes 없이 실행해 사람에게 보여 주고, 사람이 설치하라고 답한 뒤에만 붙입니다.

준비물: Git, Python 3.11 이상
원본: https://github.com/revfactory/codex-harness
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_URL = "https://github.com/revfactory/codex-harness.git"


def stop(message):
    """안내 문구를 보여주고 설치를 멈춥니다."""
    print(f"\n{message}", file=sys.stderr)
    sys.exit(1)


def run(*command):
    """명령을 실행하고, 성공하면 True를 돌려줍니다."""
    return subprocess.run(command).returncode == 0


def main():
    # ① 준비물 점검
    if sys.version_info < (3, 11):
        stop("Python 3.11 이상이 필요합니다.")
    if shutil.which("git") is None:
        stop("Git이 필요합니다.")

    # ② 설치할 폴더 확인 (경로를 안 주면 이 파일이 들어 있는 프로젝트, 그 밖에는 지금 터미널이 있는 폴더)
    sys.stdout.reconfigure(line_buffering=True)  # 에이전트가 실행할 때도 안내와 원본 설치기의 출력 순서가 맞게
    yes = "--yes" in sys.argv[1:]
    args = [a for a in sys.argv[1:] if a != "--yes"]
    if len(args) > 1:
        stop("사용법: py install-revfactory-codex-harness.py [프로젝트 경로] [--yes]")
    here = Path(__file__).resolve().parent
    default = here.parents[1] if here.parts[-2:] == ("tools", "setup") else Path(".")
    target = Path(args[0] if args else default).expanduser().resolve()
    if not target.is_dir():
        stop(f"폴더를 찾을 수 없습니다: {target}")
    print(f"\n설치 대상 프로젝트: {target}\n")

    # ③ 임시 폴더 준비. with 블록이 끝나면 성공·취소·오류 모두 자동으로 지워집니다.
    with tempfile.TemporaryDirectory(prefix="codex-harness-", ignore_cleanup_errors=True) as temp:
        source = Path(temp) / "codex-harness"

        # ④ 원본 다운로드 (줄바꿈 문자를 바꾸지 않고 원본 그대로 받습니다)
        if not run("git", "clone", "--depth", "1", "-c", "core.autocrlf=false", REPO_URL, str(source)):
            stop("원본 다운로드에 실패했습니다. 프로젝트는 변경되지 않았습니다.")
        version = subprocess.run(
            ["git", "-C", str(source), "log", "-1", "--format=%h (%cd)", "--date=short"],
            capture_output=True, text=True,
        ).stdout.strip()
        print(f"\n받은 원본 버전: {version}\n")

        # Windows의 Git은 원본 안의 바로가기(심볼릭 링크)를 작은 파일로 받습니다.
        # 그런 경우 바로가기가 가리키던 폴더를 그 자리에 복사해 둡니다.
        link = source / ".agents" / "skills" / "harness"
        if not (link / "SKILL.md").is_file():
            link.unlink(missing_ok=True)
            shutil.copytree(source / "skills" / "harness", link)

        installer = source / "scripts" / "install.py"
        validator = source / "scripts" / "validate.py"

        # ⑤ 리허설: 실제로 쓰지 않고 쓸 파일 목록만 확인합니다. 충돌이 있으면 여기서 멈춥니다.
        if not run(sys.executable, str(installer), "--target", str(target), "--dry-run"):
            stop("사전 검사에서 멈췄습니다. 위 ERROR를 확인하세요. 프로젝트는 변경되지 않았습니다.")

        # ⑥ 사용자 확인 (y 외에는 모두 취소)
        print("\n대상 경로와 위 파일 목록을 확인하세요.")
        try:
            reply = "y" if yes else input("실제 설치를 진행할까요? [y/N] ")
        except EOFError:
            reply = ""
            print("\n(터미널이 아닌 곳에서 실행되어 묻지 못했습니다. AI 에이전트라면 여기서 멈추고 위 내용을 사람에게 보여 주세요. 설치해 달라는 처음 요청은 이 물음의 답이 아닙니다. 이 내용을 본 사람이 설치하라고 답한 뒤에만 --yes를 붙여 다시 실행하세요.)")
        if reply.strip().lower() != "y":
            print("\n설치를 취소했습니다.")
            return

        # ⑦ 설치  ⑧ 검증
        if not run(sys.executable, str(installer), "--target", str(target)):
            stop("설치 중 오류가 발생했습니다. 위 ERROR를 확인하세요.")
        if not run(sys.executable, str(validator), "--project", str(target)):
            stop("설치는 되었지만 검증에 실패했습니다. 위 ERROR에 나온 파일을 확인하세요.")

    # ⑨ 완료 (임시 폴더는 이미 지워졌습니다)
    print(f"\n설치와 검증이 완료되었습니다: {target}")
    print("이 프로젝트에서 새 Codex 세션을 시작하고 $harness를 호출하세요.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n설치를 중단했습니다.")
        sys.exit(130)
