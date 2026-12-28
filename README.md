# ai-project-template

**ai-project-template은 사람이 AI 에이전트에게 프로젝트를 맡길 때 사용하는 폴더 구조이며, 일의 맥락(context)과 기록(memory)입니다. APT는 ai-project-template의 닉네임입니다. 아파트처럼 방마다 쓰임이 정해진 폴더입니다.**

에이전트는 대화만 하는 챗봇과 달리, 폴더의 파일을 읽고 쓰면서 일을 합니다. 에이전트에게 APT를 열어 주면 같은 규칙으로 일하고 기록을 남깁니다. 개발자가 아니어도 쓸 수 있습니다.

## 시작하기

1. 받기: [저장소](https://github.com/simmany/ai-project-template) 첫 화면의 초록색 **Code** 버튼을 누르고 **Download ZIP**을 고릅니다([바로 받기](https://github.com/simmany/ai-project-template/archive/refs/heads/main.zip)). 압축을 풀고, `AGENTS.md`가 바로 보이는 폴더의 이름을 프로젝트 이름으로 바꿉니다.
   - 저장소를 살펴보거나 새 버전을 따라가려면 Git으로 받아도 됩니다. Git이 설치되어 있다면 터미널에서 아래 명령을 입력합니다. `git clone`은 저장소를 통째로 컴퓨터에 복사해 오는 명령이고, 명령을 입력한 위치에 `ai-project-template` 폴더가 생깁니다. 이렇게 받은 폴더는 이 저장소와 연결되어 있으니, 프로젝트로 쓸 폴더는 위의 ZIP으로 받습니다.
     ```
     git clone https://github.com/simmany/ai-project-template
     ```
2. 열기: ChatGPT Work, Claude Cowork, Codex, Claude Code 가운데 쓰는 에이전트에서 이 폴더를 엽니다. 방법은 [1단계](https://github.com/simmany/ai-project-template-help/blob/v1.12.3/step1_open-folder.md)에 있습니다.
3. 맡기기: 아래처럼 보냅니다. 괄호 자리에 맡길 일을 적습니다.

```
AGENTS.md를 먼저 읽고, (맡길 일)을 진행해줘.
```

사람이 채울 곳은 `project/`와 `input/`입니다. `project/BRIEF.md`(프로젝트 의뢰서)에 이 프로젝트의 목표와 기준을, `input/`에 자료를 넣어 두면 "초안 작성해"처럼 짧게 말해도 됩니다. 둘 다 비워 두고 시작해도 됩니다. 의뢰서의 작성 안내는 미리보기에서 보이지 않으니 편집 화면에서 엽니다. 절마다 적을 것과 길어진 절을 파일로 나누는 법은 [의뢰서 쓰는 법](https://github.com/simmany/ai-project-template-help/blob/v1.12.3/brief.md)에 있습니다. 목표를 혼자 적기 어려우면 "이 프로젝트의 목표부터 정하자"고 보냅니다. 에이전트가 하나씩 물어 적어 줍니다.

프로젝트 하나에 폴더 하나를 씁니다. 다른 프로젝트를 시작할 때는 폴더를 새로 받습니다.

## 폴더 구성

```
프로젝트 폴더/
├── AGENTS.md               원칙. 폴더 구조와 맥락을 정의한다
├── CLAUDE.md, GEMINI.md    AGENTS.md로 이어 주는 연결 파일
├── PERSONAL-AGENT.md       퍼스널 에이전트용 규칙
├── project/                이 프로젝트의 규칙. 사람이 쓴다
│   └── BRIEF.md            프로젝트 의뢰서. 목표, 기준, 배경과 문제, 용어
├── rules/                  일반 규칙. APT가 제공한다
│   ├── workflow.md         REQ·RES, 상태, 설계도, 버전의 규칙
│   ├── skills.md           APT 스킬의 인덱스
│   └── coding.md           비개발자가 간과하기 쉬운 바이브코딩 규칙
├── skills/                 APT 스킬. 최소한만 제공한다
│   ├── prd-interview/      목표, 기준, 지킬 제약을 물어 project/를 채운다
│   ├── document-interview/ 목차, 작가·독자 페르소나를 물어 project/를 채운다
│   └── architecture-design/ 필요할 때 프로그램의 구조를 설계한다
├── input/                  받은 자료 [빈 폴더]
├── workflow/               업무요청서(REQ)와 두 양식
│   └── history/            처리 결과(RES)
├── _workspace/
│   ├── memory/             status.md. 필요하면 STRUCTURE.md
│   └── drafts/             작업 자료 [빈 폴더]
├── output/                 결과물 [빈 폴더]
├── tools/
│   ├── setup/              하네스 설치 스크립트 6개, README.md
│   └── checks/             기록 점검기
└── README.md, LICENSE, .gitignore
```

프로그램을 맡길 때 기술은 몰라도 됩니다. 하려는 일과 함께 어떤 컴퓨터에서 누가 쓰는지, 새로 설치해도 되는지, 자료를 밖으로 보내도 되는지를 적어 보냅니다. 에이전트는 필요할 때 먼저 설계하고, 이미 정한 범위의 작은 수정은 바로 처리합니다. 비용이 들거나, 새로 설치하거나, 자료를 밖으로 보내는 일은 허락한 범위에서만 합니다.

계속 쓰는 코드는 에이전트가 `codebase/` 폴더를 만들어 그 안에 둡니다. 이 폴더를 다른 사람에게 다시 나눠 줄 때는 `LICENSE`를 남겨 둡니다.

## 작업 후 확인할 곳

| 확인하려는 것 | 볼 곳 |
|---|---|
| 무엇을 맡겼고, 정한 것이 결과에 반영됐나 | `workflow/`의 REQ와, `workflow/history/`에 있는 같은 번호의 RES. RES의 '적용한 컨텍스트'를 봅니다 |
| 결과물은 어디 있나 | `output/` |
| 지금 어디까지 왔고, 다음 할 일은 무엇인가 | `_workspace/memory/status.md` |

## 단계별 안내

처음이라면 [안내 저장소](https://github.com/simmany/ai-project-template-help/tree/v1.12.3)의 1단계부터 따라 합니다. '교육 제안서'라는 예제로 해 보는 실습이고, 2단계까지만 해도 쓸 수 있습니다. 막히면 [막혔을 때](https://github.com/simmany/ai-project-template-help/blob/v1.12.3/troubleshooting.md)를, 쓰던 폴더가 있으면 [이전 판에서 옮기기](https://github.com/simmany/ai-project-template-help/blob/v1.12.3/migration.md)를 봅니다.

## 버전과 라이선스

- 지금 버전은 v1.12.3입니다. 바뀐 내용은 [릴리스](https://github.com/simmany/ai-project-template/releases)에 있습니다.
- MIT 라이선스입니다. 전문은 [LICENSE](LICENSE)에 있습니다. 저작권자: Su-Ho Yoo

## 용어집 (Glossary)

| 용어 | 뜻 |
|---|---|
| **사람** (human) | 목표와 기준을 정하고, 일을 맡기고, 결과를 확인하는 쪽 |
| **챗봇** (chatbot) | 언어 모델의 대화 창구. 질문에 답하고 초안과 아이디어를 준다. 답은 사람이 고쳐 쓸 **재료**다 |
| **에이전트** (AI agent) | 손발을 갖춘 AI. 파일 읽기·쓰기, 검색 같은 도구로 맡은 일을 여러 단계에 걸쳐 해낸다. 결과물은 사람이 확인할 **검토 전 완성본**이다 |
| **코딩 에이전트** (coding agent) | AI 개발자. 코드를 읽고, 쓰고, 실행하고, 오류를 고친다. Claude Code, Codex, Antigravity 등 |
| **업무 에이전트** (work agent) | AI 실무자. 업무를 목표 단위로 맡아 보고서, 제안서, 분석표 같은 결과물까지 만든다. ChatGPT Work와 Claude Cowork(각각 ChatGPT와 Claude에 통합되는 중), Gemini 등 |
| **작업 에이전트** | 코딩 에이전트와 업무 에이전트를 함께 부르는 말. `AGENTS.md`를 따른다 |
| **퍼스널 에이전트** (personal agent) | 늘 곁에 있는 AI 비서. APT에서는 진행 상황을 사람에게 알리고, 사람이 승인한 일을 작업 에이전트에게 넘긴다. `PERSONAL-AGENT.md`를 따른다 |
| **프로젝트** (project) | 하나의 목표나 결과물을 위해 여러 작업과 자료를 한데 묶은 업무 단위이자 작업 공간. APT에서는 폴더 하나가 프로젝트 하나다 |
| **스킬** (skill) | 에이전트의 업무 매뉴얼. 특정 업무의 절차, 기준, 참고 자료를 담아 두고 필요할 때 불러와 쓴다 |
| **APT 스킬** | APT가 `rules/skills.md`와 `skills/`로 제공하는 최소한의(minimal) 스킬 |
| **개인 스킬** (personal skill) | 사람이 자기 계정이나 컴퓨터에 더해, 그 사람의 모든 프로젝트에서 쓰는 스킬 |
| **프로젝트 스킬** (project skill) | 작업 에이전트에 연결한 프로젝트나 저장소 안에서만 쓰는 스킬 |
| **맥락** (context) | 에이전트가 일할 때 보는 것. 목표, 기준, 규칙, 자료 |
| **기록** (memory) | 무엇을 요청했고, 어떻게 처리했고, 지금 어디까지 왔는지를 폴더에 파일로 남긴 것. 에이전트가 따로 보관하는 장기 기억(메모리)과는 다르다 |
| **BRIEF** | 프로젝트 의뢰서(`project/BRIEF.md`). 프로젝트 전체의 목표와 기준을 적는다. 이번 요청에 쓸 것은 REQ에 적는다 |
| **REQ, RES** | 업무요청서와 그 처리 결과. 번호가 같은 것끼리 짝이다 |
| **하네스** (harness) | 이 프로젝트에 맞는 에이전트 팀과 프로젝트 스킬을 만들어 주는 도구. 설치는 선택이다 |

더 많은 말의 뜻은 안내 저장소의 [용어 정리](https://github.com/simmany/ai-project-template-help/blob/v1.12.3/glossary.md)에 있습니다.
