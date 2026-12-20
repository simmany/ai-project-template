# AI 프로젝트 템플릿 · v1.11.0

**같은 “초안 작성해”라도 어떤 자료와 판단 기준을 준비했는지에 따라 결과가 달라집니다.** 이 폴더는 사람의 업무 방식을 기록하고, AI가 실제로 무엇을 반영했는지 대조할 수 있게 해 줍니다. 문서 작성, 조사, 분석, 코딩과 업무 자동화에 함께 씁니다.

## 3분 안에 시작하기

1. 압축을 풀어 `AGENTS.md`가 보이는 폴더를 한 업무에 하나씩 복제합니다. 첫 실행 전 원본은 따로 보관합니다.
2. `input/`에 업무 배경이나 원자료를 넣습니다. `AGENTS.md`의 ‘프로젝트별 업무 원칙’에 우선순위를 적습니다. 기획서라면 정한 목차와 작가·독자 페르소나를 `rules/` 바로 아래에 둡니다.
3. 에이전트에서 **이 폴더 하나**를 열고 읽기·쓰기 범위를 확인합니다. 공통 지침을 자동으로 읽지 않는 환경은 프로젝트 지침에 “이 폴더의 AGENTS.md를 먼저 읽고 따르세요.”를 넣습니다.
4. [업무요청서](workflow/REQ-TEMPLATE.md)를 복사해 목표·참고 자료·요청 사항을 채우고 “REQ-001 실행해.”라고 보냅니다. 자료가 준비돼 있고 작성할 대상이 하나라면 “초안 작성해.”라고 바로 요청할 수도 있습니다.

처음 쓰는 빈 프로젝트에는 업종별 목차와 페르소나가 없습니다. 준비된 파일로 바로 비교하려면 **[기획서 실습 A와 B](help/practice/README.md)** 중 하나를 별도 위치에 풀고 그 폴더만 엽니다. 템플릿을 쓰기 위한 공통 프로그램 설치는 필요하지 않습니다.

## 작업 후 다섯 곳을 확인하세요

| 확인하려는 것 | 예시 경로 |
|---|---|
| 내가 무엇을 맡겼는가 | `workflow/2026-12-20_REQ-001.md` |
| 어떤 자료가 어느 부분에 반영됐고 무엇을 확인했는가 | `workflow/history/2026-12-20_RES-001.md`의 **적용한 컨텍스트**와 검증 결과 |
| 내가 받을 초안·납품본은 어디에 있는가 | Git 사용 시 `output/기획서.md` · 미사용 시 `output/기획서_v1.0.0.md` |
| 다음 사람이 고치려면 어떤 부분을 함께 봐야 하는가 | Git 사용 시 `blueprints/기획서.md` · 미사용 시 `blueprints/기획서_v1.0.0.md` |
| 내일 어디서 이어서 할까 | [_workspace/memory/status.md](_workspace/memory/status.md) |

확인 질문 하나로 시작해 보세요. “독자 페르소나가 반영됐다고 했는데, 그 독자의 판단에 필요한 정보가 초안 어느 문장이나 표에 있지?”

## 이전 판본으로 돌아가려면

**“기획서 예산표의 오타만 고쳐줘.”** 결과물의 현재 버전이 `1.2.3`이라면 정정본은 `1.2.4`입니다. 설계에 바뀐 내용이 없다면 설계서는 기존 판본을 그대로 사용합니다.

| 관리 방식 | 정정 후 확인할 것 |
|---|---|
| Git으로 관리 | `output/기획서.md` 경로가 유지됩니다. RES에서 버전과 커밋 ID를 확인합니다. 커밋 대기 중이면 작업 완료와 이력 저장을 구분합니다. |
| Git 미사용 | `output/기획서_v1.2.3.md`가 그대로 있고 `output/기획서_v1.2.4.md`가 새로 생깁니다. |

두 방식 모두 **기존 사용법이 깨지면 2.0.0, 호환되는 기능을 추가하면 1.3.0, 오류만 고치면 1.2.4**입니다. 세 예시의 출발점은 모두 1.2.3입니다. Git 없이 시작하는 첫 파일은 `_v1.0.0`을 붙입니다. 템플릿 자체의 버전과 업무 파일의 번호는 별개입니다.

[버전 관리 규칙](rules/versioning.md) · [설계서와 결과물의 검수 기준](criteria/blueprint.md) · [기존 파일 이관](help/migration.md)

## 사람이 준비하는 네 가지

| 구분 | 적어 보는 질문 | 위치 |
|---|---|---|
| 원칙 · Principle | 판단이 충돌하면 무엇을 우선할까? | [AGENTS.md](AGENTS.md) |
| 규칙 · Rule | 어떤 행동과 제약을 지킬까? | [rules/](rules/) |
| 절차 · Procedure | 어떤 순서와 방법을 반복할까? | [skills/](skills/) |
| 기준 · Criteria | 무엇을 확인하면 결과를 받을 수 있을까? | [criteria/](criteria/) |

반복할 지침과 이번 결과물의 설계를 구분합니다. [설계서 양식](blueprints/BLUEPRINT-TEMPLATE.md)은 결과물별로 채웁니다. 코딩에서는 화면·처리·저장·운영 조건을 따로 검토합니다. 비즈니스 문서에서는 독자의 질문과 근거, 결론이 어디서 연결되는지 남깁니다.

## 폴더 운영

- `input/`에 원자료를 보관합니다. `workflow/`에 REQ를 두고 `workflow/history/`에 같은 날짜·번호의 RES를 보관합니다. [처리 결과 양식](workflow/RES-TEMPLATE.md)은 이력 폴더 밖에 있습니다.
- `_workspace/`는 AI의 작업실입니다. `drafts/`는 조사·비교·실험·작성·검증 공간이고 `memory/status.md`는 최신 상태입니다.
- `output/`에 사용자 전달본을 둡니다. `blueprints/`의 설계서와 함께 파일별로 버전을 관리합니다. 재사용 프로그램은 필요한 시점에 `codebase/<앱이름>/`를 만들어 관리합니다.
- [tools/setup/](tools/setup/README.md)은 설치·환경 구성 관련 도구입니다. 에이전트 팀을 설계해 주는 [하네스의 설치 스크립트](tools/setup/harness.md)도 여기에 있습니다(선택). [기록 점검](tools/checks/README.md)은 선택 사항입니다.
- [CLAUDE.md](CLAUDE.md)와 [GEMINI.md](GEMINI.md)는 공통 지침으로 연결합니다. [PERSONAL-AGENT.md](PERSONAL-AGENT.md)는 사람이 별도로 등록한 개인 에이전트가 사용합니다.
- 같은 일을 처음부터 돌릴 때는 원본을 보존하고 **복제본의 `workflow/history/`만 비우면 요청 기록을 고치지 않고** 시작할 수 있습니다. 독립 비교에는 생성물·기억·설계서가 섞이지 않은 첫 실행 전 복제본과 새 세션을 사용합니다.

## 단계별 실습

| 단계 | 할 일 |
|---|---|
| [1. 프로젝트 열기](help/step1_open-folder.md) | 프로젝트와 실제 파일 접근 범위 확인 |
| [2. 첫 요청](help/step2_first-request.md) | 대화로 업무를 맡기고 결과 찾기 |
| [3. 원자료](help/step3_input.md) | 교육 요청서를 넣고 제안서 다듬기 |
| [4. 업무 지침](help/step4_rules.md) | 목차, 작가와 독자, 절차와 검수 조건 준비 |
| [5. 요청과 처리 결과](help/step5_workflow.md) | 상대경로와 실제 반영 증거 비교 |
| [6. 코딩](help/step6_coding.md) | 계산 도구 제작과 기능 제거, 저장 방식 검토 |
| [7. 맥락과 기억](help/step7_context-memory.md) | 이어 하기와 새로 실행하기 구분 |
| [8. 개인 에이전트](help/step8_personal-agent.md) | 권한 등록, 확인·위임·후속 조치 |

[문제 해결](help/troubleshooting.md) · [v1.10에서 옮기기](help/migration.md) · [실습 프로젝트](help/practice/README.md) · [산업 동향 보고서 예시](help/research-example.md) · [개편 설계안 최종본](help/ai-project-template_개편_설계안_v1.11.0.md) · [대화 도해 모음](help/mermaid.md) · [패키지 검증](help/verification.md)

[원본 프로젝트](https://github.com/simmany/ai-project-template) · v1.10 기반의 v1.11.0 배포용 폴더 · [MIT License](LICENSE) · Copyright © 2026 Su-Ho Yoo
