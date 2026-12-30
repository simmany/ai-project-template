# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""codex-harness 설치 도우미 (Windows · Mac · Linux 공통)

설치할 프로젝트 폴더에서 터미널을 열고 실행하세요.
  Windows : py .apt\\tools\\setup\\install-revfactory-codex-harness.py
  Mac     : python3 .apt/tools/setup/install-revfactory-codex-harness.py
  uv      : uv run .apt/tools/setup/install-revfactory-codex-harness.py   (맞는 Python이 없으면 uv가 받아 씁니다)
  이 파일이 프로젝트의 .apt/tools/setup/ 안에 있으면 그 프로젝트에 설치합니다.
  다른 폴더에 설치하려면 끝에 경로를 붙이세요: ... install-revfactory-codex-harness.py C:\\Projects\\abc
  묻지 않고 설치하려면 --yes를 붙이세요. AI 에이전트는 먼저 --yes 없이 실행해 사람에게 보여 주고, 사람이 설치하라고 답한 뒤에만 붙입니다.
  --yes 없이 실행해도 원본을 임시 폴더에 내려받아 쓸 파일을 확인합니다(프로젝트에는 쓰지 않습니다).

준비물: Git, Python 3.11 이상, 인터넷 연결
원본: https://github.com/revfactory/codex-harness
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_URL = "https://github.com/revfactory/codex-harness.git"
USAGE = "사용법: py install-revfactory-codex-harness.py [프로젝트 경로] [--yes]"


def stop(message):
    """안내 문구를 보여주고 설치를 멈춥니다."""
    print(f"\n{message}", file=sys.stderr)
    sys.exit(1)


def run(*command):
    """명령을 실행하고, 성공하면 True를 돌려줍니다."""
    return subprocess.run(command).returncode == 0


def helper_python():
    """하네스를 쓰는 동안 도우미 스크립트를 실행할 python3을 찾아 (알릴 글, 3.11 이상인가)를 돌려줍니다."""
    # uv run이나 가상 환경의 python3은 쓰는 동안에는 없으므로 빼고 찾습니다.
    env_bin = str(Path(sys.executable).parent) if sys.prefix != sys.base_prefix else None
    search = os.pathsep.join(p for p in os.environ.get("PATH", "").split(os.pathsep) if p != env_bin)
    path = shutil.which("python3", path=search)
    # Xcode 도구가 없는 Mac의 /usr/bin/python3은 설치 창을 띄우므로 실행하지 않습니다.
    try:
        if path == "/usr/bin/python3" and sys.platform == "darwin" and subprocess.run(["xcode-select", "-p"], capture_output=True).returncode != 0:
            path = None
        version = subprocess.run([path, "-c", "import sys; print('%d.%d.%d' % sys.version_info[:3])"],
                                 capture_output=True, text=True, timeout=20).stdout.strip() if path else ""
    except (OSError, subprocess.SubprocessError):
        version = ""
    if not version:
        return "찾지 못했습니다. 도우미 스크립트는 Python 3.11 이상으로 실행해야 합니다.", False
    if tuple(int(n) for n in version.split(".")[:2]) < (3, 11):
        return f"{version} ({path}) → 3.11보다 낮습니다. 도우미 스크립트(python3 .agents/skills/harness/scripts/...)가 실패할 수 있습니다.", False
    return f"{version} ({path})", True


def leftover_errors(installer, validator, target, temp):
    """프로젝트에 원래 있던 스킬·역할·설정의 문제 가운데 설치한 뒤에도 남을 것을 찾습니다(원본 검증기는 프로젝트 전체를 봅니다).

    관련 파일만 임시 폴더에 복사해 거기에 먼저 설치해 보고, 설치 전에도 있었고 설치 뒤에도 남는 ERROR 줄만 돌려줍니다.
    """
    def errors(project):
        result = subprocess.run([sys.executable, str(validator), "--project", str(project)], capture_output=True, text=True,
                                encoding="utf-8", errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8:replace"})
        return [line for line in (result.stdout + result.stderr).splitlines() if line.startswith("ERROR")]

    before = errors(target)
    if not before:
        return []
    try:
        stage = Path(temp) / "stage"
        stage.mkdir()
        stage = stage.resolve()
        for name in ("AGENTS.md", ".codex", ".agents", ".harness"):
            if (target / name).is_dir():
                shutil.copytree(target / name, stage / name, symlinks=True)
            elif (target / name).is_file():
                shutil.copy2(target / name, stage / name)
        if subprocess.run([sys.executable, str(installer), "--target", str(stage)], capture_output=True).returncode != 0:
            return []
        after = [line.replace(str(stage), str(target)) for line in errors(stage)]
    except OSError:
        return []
    return [line for line in before if line in after]


def main():
    # 출력 순서를 맞추고, 한글을 쓸 수 없는 출력(영문 Windows에서 출력을 넘겨받을 때 등)에서는 UTF-8로 내보냅니다.
    for stream in (sys.stdout, sys.stderr):
        try:
            "한글".encode(stream.encoding)
            stream.reconfigure(line_buffering=True, errors="replace")
        except (UnicodeError, LookupError, TypeError):
            stream.reconfigure(line_buffering=True, encoding="utf-8", errors="replace")
    os.environ.setdefault("PYTHONIOENCODING", f"{sys.stdout.encoding}:replace")  # 원본의 설치기와 검증기도 같은 방식으로 출력

    # ① 준비물 점검
    if sys.version_info < (3, 11):
        stop("Python 3.11 이상이 필요합니다.")
    if shutil.which("git") is None:
        stop("Git이 필요합니다.")

    # ② 설치할 폴더 확인 (경로를 안 주면 이 파일이 들어 있는 프로젝트, 그 밖에는 지금 터미널이 있는 폴더)
    yes = "--yes" in sys.argv[1:]
    args = [a for a in sys.argv[1:] if a != "--yes"]
    if "-h" in args or "--help" in args:
        print(__doc__)
        return
    if len(args) > 1 or any(a.startswith("-") for a in args):
        stop(USAGE)
    here = Path(__file__).resolve().parent
    default = here.parents[2] if here.parts[-3:] == (".apt", "tools", "setup") else Path(".")
    target = Path(args[0] if args else default).expanduser().resolve()
    if not target.is_dir():
        stop(f"폴더를 찾을 수 없습니다: {target}")
    print(f"\n설치 대상 프로젝트: {target}")
    print(f"설치에 쓰는 Python: {sys.version.split()[0]} ({sys.executable})")
    helper_note, helper_ok = helper_python()
    print(f"쓰는 동안의 python3: {helper_note}")
    print("\n원본을 임시 폴더에 내려받아, 원본 설치기의 리허설(--dry-run)로 쓸 파일을 확인합니다. 이 단계에서는 프로젝트에 쓰지 않습니다.\n")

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
        leftover = leftover_errors(installer, validator, target, temp)
        if leftover:
            print("\n" + "\n".join(leftover), file=sys.stderr)
            stop("사전 검사에서 멈췄습니다. 이 프로젝트에 원래 있던 스킬·역할·설정에 위 문제가 있어, 설치해도 검증을 통과하지 못합니다.\n"
                 "위 파일을 먼저 고친 뒤 다시 실행하세요. 프로젝트는 변경되지 않았습니다.")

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
            stop("설치는 되었지만 검증에 실패했습니다. 위 ERROR에 나온 파일을 확인하세요. 설치기가 쓴 파일은 위의 Wrote 줄에 있습니다.")

    # ⑨ 완료 (임시 폴더는 이미 지워졌습니다)
    print(f"\n설치와 검증이 완료되었습니다: {target}")
    print("이 프로젝트에서 새 Codex 세션을 시작하고 $harness를 호출하세요.")
    if not helper_ok:
        print(f"\n참고: 쓰는 동안의 python3: {helper_note}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n설치를 중단했습니다.")
        sys.exit(130)
