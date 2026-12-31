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
  묻지 않고 설치하려면 --yes=확인값을 붙이세요. 미리보기에서 출력한 확인값은 원본 커밋, 대상 폴더, 설치 예정 출력에 대응합니다. 이 중 하나라도 달라지면 새로 확인하세요.
  AI 에이전트는 먼저 --yes 없이 실행해 사람에게 보여 주고, 사람이 설치하라고 답한 뒤에만 붙입니다.
  미리보기에서도 고정된 외부 원본의 설치기·검증기를 실행합니다. 기존 오류가 있으면 임시 폴더에 시험 설치합니다.

준비물: Git, Python 3.11 이상, 인터넷 연결
원본: https://github.com/revfactory/codex-harness
"""

import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_URL = "https://github.com/revfactory/codex-harness.git"
PINNED_COMMIT = "80f8217b5b6d3f220a31f05f9c0adaf09dac40f4"
USAGE = "사용법: py install-revfactory-codex-harness.py [프로젝트 경로] [--yes=확인값]"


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


def prepare_source(temp):
    """고정한 커밋만 받아 확인한 뒤 설치기와 검증기의 경로를 돌려준다."""
    source = Path(temp) / "codex-harness"
    if not re.fullmatch(r"[0-9a-f]{40}", PINNED_COMMIT):
        stop("원본 커밋 설정을 확인하세요.")
    # 실행 환경이 가리키는 다른 저장소와 새 저장소의 기본 해시(sha256) 설정이 끼어들지 않게 합니다.
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES"):
        os.environ.pop(name, None)
    os.environ["GIT_DEFAULT_HASH"] = "sha1"
    git = ["git", "-C", str(source)]
    if not (run("git", "init", "-q", str(source)) and
            run(*git, "fetch", "--quiet", "--no-tags", "--depth=1", REPO_URL, PINNED_COMMIT)):
        stop("고정한 원본을 받지 못해 중단했습니다. 프로젝트는 변경되지 않았습니다.")
    revision = subprocess.run([*git, "rev-parse", "--verify", "FETCH_HEAD^{commit}"],
                              capture_output=True, text=True)
    if revision.returncode or revision.stdout.strip() != PINNED_COMMIT:
        stop("지정한 원본 커밋과 일치하지 않아 중단했습니다.")
    if not run(*git, "-c", "core.autocrlf=false", "checkout", "--quiet", "--detach", PINNED_COMMIT):
        stop("지정한 원본을 준비하지 못해 중단했습니다.")
    print(f"받은 원본 버전: {PINNED_COMMIT}")
    installer = source / "scripts" / "install.py"
    validator = source / "scripts" / "validate.py"
    for script in (installer, validator):
        if not script.is_file():
            stop(f"원본에 scripts/{script.name} 파일이 없어 중단했습니다.")
    skill = source / ".agents" / "skills" / "harness"
    if not (skill / "SKILL.md").is_file():
        # Windows에서는 Git이 원본의 심볼릭 링크를 일반 파일로 받을 수 있다.
        fallback = source / "skills" / "harness"
        if skill.is_dir() or not (fallback / "SKILL.md").is_file():
            stop("원본 스킬의 폴더 구조 또는 SKILL.md를 확인할 수 없습니다.")
        skill.unlink(missing_ok=True)
        shutil.copytree(fallback, skill)
    return installer, validator


def check_existing(installer, validator, target, temp):
    """기존 문제가 시험 설치로 해결되는지 확인한다. 검사 실행 실패는 통과로 세지 않는다."""
    def errors(project):
        result = subprocess.run([sys.executable, "-I", "-X", "utf8", str(validator), "--project", str(project)],
                                capture_output=True, text=True, encoding="utf-8", errors="replace")
        lines = [line for line in (result.stdout + result.stderr).splitlines() if line.startswith("ERROR")]
        if result.returncode == 0 and not lines and not re.search(r"^PASS\b", result.stdout, re.M):
            stop("검증기의 정상 판정을 확인하지 못해 설치를 중단합니다.")
        if result.returncode != 0 and not (result.returncode == 1 and lines):
            stop(f"검증기를 정상적으로 실행하지 못했습니다(종료 코드 {result.returncode}). 설치를 중단합니다.")
        return lines

    if not errors(target):
        return
    stage = Path(temp).resolve() / "stage"
    stage.mkdir()
    for name in ("AGENTS.md", ".codex", ".agents", ".harness"):
        entry = target / name
        if entry.is_symlink():
            stop(f"임시 폴더에서 확인할 수 없는 연결 경로입니다: {name}")
        if entry.is_dir():
            shutil.copytree(entry, stage / name, symlinks=True)
        elif entry.is_file():
            shutil.copy2(entry, stage / name)
    trial = subprocess.run([sys.executable, "-I", "-X", "utf8", str(installer), "--target", str(stage)], capture_output=True)
    if trial.returncode:
        stop("임시 폴더의 시험 설치에 실패해 중단했습니다. 대상 프로젝트는 변경되지 않았습니다.")
    pending = errors(stage)
    if pending:
        print(*[line.replace(str(stage), str(target)) for line in pending], sep="\n", file=sys.stderr)
        stop("사전 검사에서 멈췄습니다. 시험 설치 뒤에도 검증을 통과하지 못했습니다.\n"
             "위 파일을 먼저 고친 뒤 다시 실행하세요. 프로젝트는 변경되지 않았습니다.")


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
    if sys.version_info < (3, 11):
        stop("Python 3.11 이상이 필요합니다.")
    if shutil.which("git") is None:
        stop("Git이 필요합니다.")

    # ② 설치할 폴더 확인 (경로를 안 주면 이 파일이 들어 있는 프로젝트, 그 밖에는 지금 터미널이 있는 폴더)
    opts = [a for a in sys.argv[1:] if a == "--yes" or a.startswith("--yes=")]
    if len(opts) > 1 or (opts and not re.fullmatch(r"--yes=[0-9a-f]{40}[.][0-9a-f]{64}", opts[0])):
        stop("미리보기에서 받은 --yes=확인값 한 개만 사용하세요. 없으면 먼저 옵션 없이 실행하세요.")
    yes = opts[0].split("=", 1)[1] if opts else None
    args = [a for a in sys.argv[1:] if a not in opts]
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
    if yes and yes.partition(".")[0] != PINNED_COMMIT:
        stop("원본이 달라졌습니다. 옵션 없이 미리보기를 다시 실행하고 새로 확인받으세요.")
    print("미리보기에서도 고정한 외부 설치기·검증기를 실행합니다. 기존 오류가 있으면 임시 폴더에 시험 설치합니다.")

    with tempfile.TemporaryDirectory(prefix="codex-harness-", ignore_cleanup_errors=True) as temp:
        installer, validator = prepare_source(temp)

        # ⑤ 리허설: 실제로 쓰지 않고 쓸 파일 목록만 확인합니다. 충돌이 있으면 여기서 멈춥니다.
        preview = subprocess.run([sys.executable, "-I", "-X", "utf8", str(installer), "--target", str(target), "--dry-run"],
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        print(preview.stdout.decode("utf-8", errors="replace"), end="")
        if preview.returncode or not preview.stdout.strip():
            stop("사전 검사에서 멈췄습니다. 위 ERROR를 확인하세요. 프로젝트는 변경되지 않았습니다.")
        # 사용자가 본 설치 대상을 다시 확인한다. 이 값 자체가 사용자의 허락을 대신하지는 않는다.
        scope = hashlib.sha256(os.fsencode(target) + b"\0" + preview.stdout).hexdigest()
        token = f"{PINNED_COMMIT}.{scope}"
        if yes is not None and yes != token:
            stop("대상 폴더 또는 미리보기 내용이 달라졌습니다. 옵션 없이 다시 실행하고 새로 확인받으세요.")
        check_existing(installer, validator, target, temp)

        # ⑥ 사용자 확인. 대화형 설치는 같은 실행에서 방금 본 미리보기에 답한다.
        print("\n대상 경로와 위 파일 목록을 확인하세요.")
        try:
            reply = "y" if yes else input("실제 설치를 진행할까요? [y/N] ")
        except EOFError:
            reply = ""
            print("\n미리보기만 마쳤습니다. AI 에이전트라면 여기서 멈추고 위 내용을 사람에게 보여 주세요. "
                  "설치해 달라는 처음 요청은 이 물음의 답이 아닙니다. 위 대상을 확인한 사람이 설치를 승인한 뒤에만 "
                  f"다음 인자를 그대로 붙여 다시 실행하세요.\n--yes={token}")
        if reply.strip().lower() != "y":
            print("\n설치를 취소했습니다.")
            return

        # ⑦ 설치  ⑧ 검증
        if not run(sys.executable, "-I", "-X", "utf8", str(installer), "--target", str(target)):
            stop("설치 중 오류가 발생했습니다. 위 ERROR를 확인하세요.")
        if not run(sys.executable, "-I", "-X", "utf8", str(validator), "--project", str(target)):
            stop("설치는 되었지만 검증에 실패했습니다. 위 ERROR에 나온 파일을 확인하세요. 설치기가 쓴 파일은 위의 Wrote 줄에 있습니다.")

    # ⑨ 완료 (임시 폴더는 이미 지워졌습니다)
    print(f"\n설치와 검증이 완료되었습니다: {target}")
    print("이 프로젝트에서 새 Codex 세션을 시작하고 $harness를 호출하세요.")
    if not helper_ok:
        print(f"\n참고: 쓰는 동안의 python3: {helper_note}")


if __name__ == "__main__":
    try:
        main()
    except OSError as error:
        stop(f"파일이나 실행 환경을 확인하세요. 설치를 중단했습니다. {error}")
    except KeyboardInterrupt:
        print("\n설치를 중단했습니다.")
        sys.exit(130)
