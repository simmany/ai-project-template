# 실행 환경 준비 · tools/setup

이 폴더는 설치·초기 설정을 위한 도구를 두는 곳입니다. 문서 작성 실습에 여러 런타임을 일괄 설치할 필요는 없습니다. 현재 묶음의 두 점검 스크립트는 **명령 경로만 조회**합니다. 설치, 외부 접속, 설정 변경과 API 키 조회를 하지 않습니다. 하네스 설치 스크립트는 사람이 요청했을 때만 실행하며, 바뀔 것을 보여 주고 확인을 받은 뒤에 설치합니다.

| 환경 | 프로젝트 루트에서 실행 |
|---|---|
| macOS·Linux | `sh tools/setup/check.sh` |
| Windows PowerShell | `.\tools\setup\check.ps1` |

PowerShell 스크립트가 차단된 환경에서는 기존 정책을 바꾸지 않고 `Get-Command git, python, py, node, bun, uv, claude, codex, gemini -ErrorAction SilentlyContinue`처럼 필요한 명령만 직접 확인할 수 있습니다.

## 하네스 설치 스크립트 (선택)

하네스는 AI 에이전트가 이 프로젝트에 맞는 에이전트 팀과 스킬을 설계해 주는 스킬입니다. 쓰는 AI 에이전트에 맞는 것 하나만 설치합니다. 사람이 읽는 안내는 [harness.md](harness.md)에 있습니다. AI 에이전트가 설치를 맡았다면 아래 'AI 에이전트가 실행할 때'를 끝까지 읽고 시작합니다. 설치도 하나의 업무라서 업무요청서(REQ)부터 기록합니다.

| 쓰는 AI 에이전트 | 설치하는 것 | 파일(같은 일을 하는 셋) |
| --- | --- | --- |
| Claude Code | [revfactory/harness](https://github.com/revfactory/harness) → `.claude/skills/harness`, `.claude/skills/harness-evolve` | `install-revfactory-harness.py`, `.command`, `.cmd` |
| Codex | [revfactory/codex-harness](https://github.com/revfactory/codex-harness) → `.agents/skills/harness`, `.codex/agents/` 다섯 파일, `.codex/config.toml`, AGENTS.md 끝의 블록 | `install-revfactory-codex-harness.py`, `.command`, `.cmd` |

| 확인할 것 | 내용 |
| --- | --- |
| 대상 환경 | `.py`는 Windows와 Mac, `.command`는 Mac, `.cmd`는 Windows용입니다. 실제로 돌려 본 것은 macOS 27.3이고, Windows에서는 돌려 보지 못했습니다([패키지 검증](../../help/verification.md)). |
| 받아 오는 곳 | 위 표의 GitHub 원본 저장소에서 그때의 최신판을 받습니다. 판을 고정하지 않습니다. Codex용은 미리보기(`--yes` 없이 실행)에서도 원본을 임시 폴더에 내려받아 쓸 파일을 확인합니다. 받을 때마다 "받은 원본 버전"("Source version")을 출력하니, 미리보기와 설치의 버전이 다르면 그 사이에 원본이 바뀐 것입니다. |
| 쓰는 곳과 권한 | 설치하는 파일은 이 프로젝트 폴더 안에만 씁니다. 받아 온 원본은 임시 폴더에 두었다가 지웁니다. 관리자 권한이 필요 없고, 계정 전체의 설정과 이 폴더의 `skills/`는 바꾸지 않습니다. |
| 다시 실행할 때 | Claude Code용은 이미 설치돼 있으면 덮어쓰지 않고 멈춥니다. Codex용은 쓸 파일을 먼저 검사해, 역할 파일처럼 내용이 다른 파일이 이미 있으면 멈춥니다. `AGENTS.md` 끝의 블록은 원래 글로 다시 쓰고, `.codex/config.toml`에 더해 둔 줄은 그대로 둡니다. |
| 실패했을 때 | 원본을 받지 못했거나 검사에서 멈췄으면 프로젝트는 바뀌지 않습니다. Codex용은 원래 있던 스킬·역할·설정에 원본의 검증기가 오류로 보는 것이 있을 때도 쓰기 전에 멈춥니다. "설치는 되었지만"("Installed, but")으로 시작하는 줄이 나오면 파일은 생긴 것입니다. "파일을 복사하지 못했습니다"("Could not copy the files")나 "설치 중 오류가 발생했습니다"가 나오면 파일 일부가 생겼을 수 있으니, 아래 '설치한 뒤'의 목록으로 확인합니다. |
| 지우는 방법 | 아래 '설치한 뒤'에 있습니다. |
| 비밀값 | 받지 않고 적지도 않습니다. 공개 저장소를 받아 옵니다. |

준비물: Git. Claude Code용은 Python 3.10 이상(`.command`, `.cmd`는 Python 없이 됨). Codex용은 설치할 때 Python 3.11 이상이나 uv, 하네스를 쓰는 동안에는 `python3`이 3.11 이상이어야 합니다(도우미 스크립트를 `python3`으로 실행. Codex용 설치 스크립트가 그 버전을 함께 알려 줍니다). uv로 실행할 때 맞는 Python이 없으면 uv가 Python을 내려받습니다.

### 실행하는 순서

위에서부터 해 보고, 실행되지 않으면 다음 줄로 넘어갑니다. 모두 이 프로젝트 폴더(맨 위)에서 실행합니다. 경로를 주지 않으면 이 프로젝트에 설치합니다. 무엇이 있는지는 위의 점검 스크립트로 먼저 볼 수 있습니다(경로만 보여 줍니다. 버전은 `python3 --version`처럼 직접 확인합니다).

1. uv: `uv run tools/setup/install-revfactory-harness.py`
2. Python: Mac은 `python3 tools/setup/install-revfactory-harness.py`, Windows는 `py tools\setup\install-revfactory-harness.py`
3. 셸 스크립트
   - Mac: `bash tools/setup/install-revfactory-harness.command` (Finder에서 두 번 눌러도 됩니다)
   - Windows: `tools\setup\install-revfactory-harness.cmd` (탐색기에서 두 번 눌러도 됩니다)

Codex용은 파일 이름의 `harness`를 `codex-harness`로 바꿉니다.

### AI 에이전트가 실행할 때

설치도 하나의 업무입니다. AGENTS.md대로 업무요청서(REQ)를 먼저 기록하고, 끝나면 처리 결과(RES)를 적고 status.md를 갱신합니다. 이 폴더의 도구는 사람이 실행하라고 한 것만 실행하고, 이 폴더의 파일을 고치지 않습니다.

uv는 맞는 Python이 없으면 Python을 내려받으므로, `uv run`이나 Codex용 `.command`·`.cmd`를 실행하기 전에 `uv python find ">=3.10"`(Codex용은 `">=3.11"`)으로 맞는 Python이 있는지 보고, 없으면 내려받아도 되는지 사람에게 먼저 묻습니다. `uv` 명령이 없다고 나와도 Codex용 `.command`는 `~/.local/bin/uv`나 `~/.cargo/bin/uv`를, `.cmd`는 `%USERPROFILE%\.local\bin\uv.exe`나 `%USERPROFILE%\.cargo\bin\uv.exe`를 찾아 쓰므로, 그 파일이 있으면 그 경로로 같은 확인을 합니다.

설치는 두 번에 나눠 합니다. 첫 답에서는 업무요청서(REQ)를 기록한 뒤, 바뀔 것을 보여 주고 설치할지 묻기까지만 합니다. 사람이 그것을 보고 설치하라고 답하면, 그다음 답에서 설치합니다. 처음에 받은 "설치해 줘"는 그 답이 아닙니다.

1. 사람이 "설치해 줘"라고만 했어도 먼저 `--yes` 없이 실행합니다. 터미널이 아니면 물을 수 없어 설치하지 않고 끝나며, 무엇을 설치하고 어떤 파일이 바뀌는지가 출력됩니다. 이것을 사람에게 보여 주고 설치할지 물은 뒤, 거기서 답을 끝냅니다. Windows의 `.cmd`는 프로젝트 경로 `.`를 붙여 실행합니다(예: `tools\setup\install-revfactory-harness.cmd .`). 인자가 없으면 끝에서 키 입력을 기다립니다.
2. 사람이 그것을 보고 설치하라고 답하면 같은 명령에 `--yes`를 붙여 다시 실행합니다. 그 답을 받기 전에는 `--yes`를 붙이지 않고, 묻는 말에 y를 넣는 방법(입력이나 파이프)도 쓰지 않습니다.
3. 끝난 뒤 결과를 알리는 줄("설치가 완료되었습니다"(Codex용은 "설치와 검증이 완료되었습니다"), "설치를 취소했습니다", 오류 문구)과 종료 코드를 사람에게 그대로 알립니다. 종료 코드가 0이 아니거나 "취소했습니다"가 나왔으면 설치가 끝나지 않은 것입니다. "설치는 되었지만"("Installed, but")으로 시작하는 줄이 나왔으면 파일은 생겼으니 그대로 알리고 지우지 않습니다. Claude Code용 `.cmd`는 영어로 알립니다("Installed into", "Cancelled", "Already installed").
4. 위의 순서를 마지막 줄까지 해도 설치되지 않았으면 다른 방법(파일을 직접 복사하거나 다른 명령으로 받기)으로 설치하지 않습니다. 무엇이 필요한지 알리고, 사람이 직접 실행하는 방법([harness.md](harness.md))을 알려 줍니다. "이미 있습니다"("Already installed")가 나오면 그 폴더를 지우지 말고 사람에게 알립니다.

### 설치한 뒤

- Claude Code: 이 프로젝트에서 Claude Code를 새로 시작하고 "하네스 구성해줘"라고 요청합니다(`/harness`로도 부를 수 있습니다).
- Codex: 이 프로젝트에서 새 Codex 세션을 시작하고 `$harness`를 부릅니다.

지우려면 설치된 폴더(`.claude/skills/harness`, `.claude/skills/harness-evolve`, 또는 `.agents/skills/harness`, `.codex/agents/harness-*.toml`)를 지웁니다. Codex용은 `.codex/config.toml`(설치할 때 새로 생겼다면. 원래 있었다면 설치가 `[agents]`에 더한 `enabled = true`, `max_concurrent_threads_per_session = 3` 줄만)과, AGENTS.md 끝에 더한 블록(`<!-- codex-harness:start -->`부터 `<!-- codex-harness:end -->`까지)도 지웁니다. Claude Code용이 `CLAUDE.md`를 새로 만든 폴더였다면 그 파일도 지웁니다(이 폴더에는 처음부터 있습니다).

## 설치 도구를 추가할 때

- 런타임·관리 도구에는 Bun, Node.js, Python, uv 등이 있습니다. 업무용 CLI로 Claude Code, Codex, Gemini, Antigravity 등을 검토할 수 있습니다. 실제로 선택한 도구의 현재 공식 명령과 지원 환경을 확인합니다.
- [harness](https://github.com/revfactory/harness), [codex-harness](https://github.com/revfactory/codex-harness) 같은 선택적 확장 도구의 설치·점검 안내도 이 위치에서 관리합니다. 각 도구의 설치 대상과 적용 범위는 다를 수 있습니다.
- 점검 → 요구 버전과 비교 → 이미 있는 도구 재사용 → 필요한 경우 변경 범위와 제거 방법 확인 → 허용된 설치 → 실제 동작 확인 순서로 진행합니다. Python이 없는 환경에서도 최초 점검을 할 수 있도록 운영체제 기본 셸을 사용합니다.
- 새 설치 스크립트에는 대상 OS와 버전, 신뢰할 수 있는 배포 출처, 설치 위치와 권한, 재실행 조건, 실패 시 복구와 제거 방법을 적습니다. 비밀값을 인수·로그·프로젝트에 넣지 않습니다. 설치용 파일을 여기에 보관해도 시스템에 자동 설치되지는 않습니다.

`tools/checks/`는 템플릿과 기록 상태를 확인합니다. `skills/`에는 재사용할 업무 절차를, `codebase/`에는 사용자가 실제로 쓰는 프로그램을 둡니다. 런타임과 외부 CLI의 설치 스크립트, 무엇이든 자동으로 설치하는 기능, `skills/`의 플랫폼별 등록, 응답 Hook은 포함하지 않습니다. 하네스가 설치하는 스킬은 `.claude/skills/`나 `.agents/skills/`에 놓이며, 맨 위의 `skills/`(업무 절차 문서)와는 다른 것입니다.
