# 하네스 설치 (선택) · .apt/tools/setup

하네스는 이 프로젝트에 맞는 에이전트 팀과 프로젝트 스킬을 만들어 주는 도구입니다. 설치하지 않아도 이 폴더는 그대로 쓸 수 있습니다. 스크립트는 사람이 요청했을 때만 실행하며, 바뀔 것을 보여 주고 확인을 받은 뒤에 설치합니다. 사람이 읽는 안내는 [하네스 설치하기](https://github.com/simmany/ai-project-template-help/blob/v1.13.1/harness.md)에 있습니다. AI 에이전트가 설치를 맡았다면 아래 'AI 에이전트가 실행할 때'를 끝까지 읽고 시작합니다. 설치도 하나의 업무라서 업무요청서(REQ)부터 기록합니다.

## 무엇을 설치하나

쓰는 에이전트에 맞는 것 하나만 설치합니다.

| 쓰는 AI 에이전트 | 설치하는 것 | 파일(같은 일을 하는 셋) |
| --- | --- | --- |
| Claude Code | [revfactory/harness](https://github.com/revfactory/harness) → `.claude/skills/harness`, `.claude/skills/harness-evolve` | `install-revfactory-harness.py`, `.command`, `.cmd` |
| Codex | [revfactory/codex-harness](https://github.com/revfactory/codex-harness) → `.agents/skills/harness`, `.codex/agents/` 다섯 파일, `.codex/config.toml`, AGENTS.md 끝의 블록 | `install-revfactory-codex-harness.py`, `.command`, `.cmd` |

설치하는 파일은 이 프로젝트 폴더 안에만 씁니다. Claude Code용은 승인 뒤 원본 최신판에서 스킬을 복사합니다. Codex용은 [이 커밋](https://github.com/revfactory/codex-harness/commit/80f8217b5b6d3f220a31f05f9c0adaf09dac40f4)을 받아 전체 ID를 확인합니다. 확인하지 못하면 중단합니다.

**Codex용은 미리보기에서도 외부 저장소의 설치기와 검증기를 현재 권한으로 실행합니다.** 기존 오류가 있으면 프로젝트 설정 일부를 임시 폴더에 복사해 그곳에서 설치와 검증을 시험합니다. 이 범위를 먼저 알리고, 외부 코드 실행이 허용된 환경에서만 시작하세요. 대상 프로젝트에 설치하는 단계는 별도로 확인받습니다.

준비물: Git. Claude Code용은 Python 3.10 이상(`.command`, `.cmd`는 Python 없이 됨). Codex용은 설치할 때 Python 3.11 이상이나 uv, 하네스를 쓰는 동안에는 `python3`이 3.11 이상이어야 합니다(도우미 스크립트를 `python3`으로 실행. Codex용 설치 스크립트가 그 버전을 함께 알려 줍니다). uv로 실행할 때 맞는 Python이 없으면 uv가 Python을 내려받습니다.

## 실행하는 순서

실행할 도구가 없으면 다음 줄을 봅니다. 원본이나 검증에 문제가 있어 중단되면 우회하지 않습니다. 모두 이 프로젝트 폴더(맨 위)에서 실행합니다. 경로를 주지 않으면 이 프로젝트에 설치합니다. 스크립트를 이 구조 밖에 두면 현재 작업 폴더가 대상이므로 명시적으로 경로를 적는 편이 좋습니다. 사용법은 `--help`로 볼 수 있습니다.

1. uv: `uv run .apt/tools/setup/install-revfactory-harness.py`
2. Python: Mac은 `python3 .apt/tools/setup/install-revfactory-harness.py`, Windows는 `py .apt\tools\setup\install-revfactory-harness.py`
3. 셸 스크립트
   - Mac: `bash .apt/tools/setup/install-revfactory-harness.command` (Finder에서 두 번 눌러도 됩니다. `.apt`는 숨김 폴더라 `Command+Shift+.`(마침표)를 눌러야 보입니다)
   - Windows: `.apt\tools\setup\install-revfactory-harness.cmd` (탐색기에서 두 번 눌러도 됩니다)

Codex용은 파일 이름의 `harness`를 `codex-harness`로 바꿉니다.

## AI 에이전트가 실행할 때

설치도 하나의 업무입니다. AGENTS.md대로 업무요청서(REQ)를 먼저 기록하고, 끝나면 처리 결과(RES)를 적고 status.md를 갱신합니다. 이 폴더의 도구는 사람이 실행하라고 한 것만 실행하고, 이 폴더의 파일을 고치지 않습니다.

uv는 맞는 Python이 없으면 Python을 내려받으므로, `uv run`이나 Codex용 `.command`·`.cmd`를 실행하기 전에 `uv python find ">=3.10"`(Codex용은 `">=3.11"`)으로 맞는 Python이 있는지 보고, 없으면 내려받아도 되는지 사람에게 먼저 묻습니다. `uv` 명령이 없다고 나와도 Codex용 `.command`는 `~/.local/bin/uv`나 `~/.cargo/bin/uv`를, `.cmd`는 `%USERPROFILE%\.local\bin\uv.exe`나 `%USERPROFILE%\.cargo\bin\uv.exe`를 찾아 쓰므로, 그 파일이 있으면 그 경로로 같은 확인을 합니다.

설치는 두 번에 나눠 합니다. 첫 답에서는 업무요청서(REQ)를 기록한 뒤, 바뀔 것을 보여 주고 설치할지 묻기까지만 합니다. 사람이 그것을 보고 설치하라고 답하면, 그다음 답에서 설치합니다. 처음에 받은 "설치해 줘"는 그 답이 아닙니다.

1. 사람이 "설치해 줘"라고만 했어도 먼저 `--yes` 없이 실행합니다. Codex용은 실행하기 전에, 위에 적은 대로 미리보기에서도 외부 코드를 실행한다는 것을 사람에게 먼저 알립니다. 터미널이 아니면 물을 수 없어 설치하지 않고 끝나며, 무엇을 설치하고 어떤 파일이 바뀌는지가 출력됩니다. 이것을 사람에게 보여 주고 설치할지 물은 뒤, 거기서 답을 끝냅니다. Windows의 `.cmd`는 프로젝트 경로 `.`를 붙여 실행합니다(예: `.apt\tools\setup\install-revfactory-harness.cmd .`). 인자가 없으면 끝에서 키 입력을 기다립니다.
2. 사람이 그것을 보고 설치하라고 답하면 같은 명령에 Claude Code용은 `--yes`를, Codex용은 미리보기에서 나온 `--yes=확인값` 전체를 그대로 붙여 다시 실행합니다. 커밋·대상 경로·설치 예정 출력이 모두 같아야 합니다. 확인값 자체는 사람의 동의를 뜻하지 않습니다. 그 답을 받기 전에는 `--yes`를 붙이지 않고, 묻는 말에 y를 넣는 방법(입력이나 파이프)도 쓰지 않습니다.
3. 끝난 뒤 결과를 알리는 줄("설치가 완료되었습니다"(Codex용은 "설치와 검증이 완료되었습니다"), "설치를 취소했습니다", 오류 문구)과 종료 코드를 사람에게 그대로 알립니다. Codex용은 실행할 때마다 고정한 원본을 다시 받습니다. 원본 커밋·대상 경로·미리보기 중 하나라도 바뀌어 멈추면 옵션 없이 다시 실행하고 새 미리보기를 보여 준 뒤 허락을 받습니다. 종료 코드가 0이 아니거나 "취소했습니다"가 나왔으면 설치가 끝나지 않은 것입니다. "설치는 되었지만"("Installed, but")으로 시작하는 줄이 나왔으면 파일은 생겼으니 그대로 알리고 지우지 않습니다. Claude Code용 `.cmd`는 영어로 알립니다("Installed into", "Cancelled", "Already installed").
4. 위의 순서를 마지막 줄까지 해도 설치되지 않았으면 다른 방법(파일을 직접 복사하거나 다른 명령으로 받기)으로 설치하지 않습니다. 무엇이 필요한지 알리고, 사람이 직접 실행하는 방법([하네스 설치하기](https://github.com/simmany/ai-project-template-help/blob/v1.13.1/harness.md))을 알려 줍니다. "이미 있습니다"("Already installed")가 나오면 기존 폴더를 유지합니다. 재설치할 때는 사람이 먼저 해당 폴더를 프로젝트 밖에 보관합니다.

## 지우는 방법

지우려면 설치된 폴더(`.claude/skills/harness`, `.claude/skills/harness-evolve`, 또는 `.agents/skills/harness`, `.codex/agents/harness-*.toml`)를 지웁니다. Codex용은 `.codex/config.toml`(설치할 때 새로 생겼다면. 원래 있었다면 설치가 `[agents]`에 더한 `enabled = true`, `max_concurrent_threads_per_session = 3` 줄만)과, AGENTS.md 끝에 더한 블록(`<!-- codex-harness:start -->`부터 `<!-- codex-harness:end -->`까지)도 지웁니다. Claude Code용이 `CLAUDE.md`를 새로 만든 폴더였다면 그 파일도 지웁니다(이 폴더에는 처음부터 있습니다).
