# 대화에서 사용한 Mermaid 도해 38개

2026년 12월 20일 논의 순서로 모은 참고 자료입니다. 당시 제품 동작을 설명한 그림, 비유, 초기 안, 결정한 구조가 함께 있습니다. 실행 규칙은 [AGENTS.md](../AGENTS.md)와 v1.11 지침에 따릅니다. 대화의 각 도해는 같은 구조가 반복되면 한 번만 수록했습니다.

- 01~16　로컬 폴더, 프로젝트·태스크, 조율과 실행, 저장 위치
- 17~22　대화와 업무 실행을 통합하는 이유
- 23~26　사람이 준비하는 맥락과 에이전트의 연계
- 27~32　실행 이력과 원칙의 위치
- 33~38　기술 선택·설계와 적용한 컨텍스트

**읽을 때 참고할 점**　27은 이전 기록 방식이며 28·29의 Hook은 후속 구상입니다. 31의 ‘중간 산출물’ 표현은 이후에 조사·실험·검증을 포함하는 ‘AI의 작업실’로 넓혔습니다. 33은 기술 기본값이 구조를 결정했던 문제 상황입니다. 34는 새 선택 절차입니다.

## 01. 프로젝트 안에서 여러 작업이 공유하는 것

문답 04　9월의 Project Coordinator가 작업 스레드와 프로젝트 공통 컨텍스트를 잇는다.

```mermaid
flowchart TD
U["사용자"] --> C["Project Coordinator"]
C --> A["작업 스레드 A"]
C --> B["작업 스레드 B"]
C --> D["작업 스레드 C"]
A --> E["프로젝트 공통 컨텍스트"]
B --> E
D --> E
E --> F["파일 · 지침 · 메모리 · 저장소"]
```

## 02. 이전 방식 · 내 컴퓨터에서 실행할 때

문답 04　로컬 가상머신의 에이전트가 프로젝트 폴더를 직접 읽고 쓴다. 모델 추론은 클라우드에 요청한다.

```mermaid
flowchart TD
subgraph PC["사용자 컴퓨터"]
A["Claude Desktop"]
B["로컬 가상머신"]
C["Cowork 에이전트"]
D["로컬 프로젝트 폴더"]
A --> B
B --> C
C <-->|직접 읽기·쓰기| D
end
C <-->|모델 추론 요청| E["Anthropic Cloud LLM"]
```

## 03. 변경된 방식 · 클라우드에서 실행할 때

문답 04　클라우드 에이전트와 데스크톱이 필요한 파일과 작업 요청을 주고받는다. 폴더 접근은 사용자가 허용한 범위로 제한된다.

```mermaid
flowchart TD
subgraph Cloud["Anthropic Cloud"]
A["Claude 계정"]
B["프로젝트 · 지침 · 메모리"]
C["클라우드 실행 환경"]
D["Cowork 에이전트"]
A --> B
B --> C
C --> D
end
subgraph PC["사용자 컴퓨터"]
E["Claude Desktop"]
F["접근을 허용한 로컬 폴더"]
E <-->|읽기·쓰기| F
end
D <-->|필요한 파일 전송 및 작업 요청| E
```

## 04. 같은 로컬 폴더를 쓰는 세 개의 Task

문답 05　세 작업이 같은 파일에 접근해도 앞선 작업에서 내린 결정까지 자동으로 공유되는 것은 아니다.

```mermaid
flowchart TD
A["Cowork"] --> B["Task 1"]
A --> C["Task 2"]
A --> D["Task 3"]
B --> E["로컬 폴더"]
C --> E
D --> E
```

## 05. 로컬 프로젝트에서 함께 쓰는 지침과 자료

문답 05　Local Project에 지침과 메모리, 참고 자료가 연결되고 여러 Task가 그 안에 놓인다.

```mermaid
flowchart TD
A["Cowork"] --> B["Local Project"]
B --> C["프로젝트 지침"]
B --> D["프로젝트 메모리"]
B --> E["로컬 폴더 및 참고자료"]
B --> F["Task 1"]
B --> G["Task 2"]
B --> H["Task 3"]
```

## 06. 프로젝트 소속 Task와 독립 Task의 공존

문답 06　전역 아래 여러 프로젝트를 두고, 프로젝트 밖에서 독립적인 작업도 시작할 수 있다.

```mermaid
flowchart TD
A["Global"] --> B["Project A"]
A --> C["Project B"]
A --> D["독립 Task"]
B --> E["Task 1"]
B --> F["Task 2"]
C --> G["Task 3"]
C --> H["Task 4"]
```

## 07. 전역 지침과 작업 폴더 지침

문답 07　모든 작업에는 전역 지침이 적용된다. 어느 폴더에서 작업하느냐에 따라 추가 지침이 달라진다.

```mermaid
flowchart TD
A["Global Instructions"] --> B["Task A"]
A --> C["Task B"]
A --> D["Task C"]
E["Folder A Instructions"] --> B
E --> C
F["Folder B Instructions"] --> D
```

## 08. 독립 작업과 프로젝트 안의 작업

문답 07　프로젝트 안에서 태스크를 시작하면 해당 프로젝트의 지침과 컨텍스트, 메모리를 활용할 수 있다.

```mermaid
flowchart TD
G["Global Instructions"]
G --> T1["독립 Task"]
G --> T2["독립 Scheduled Task"]
G --> P["Cowork Project"]
P --> I["프로젝트 지침"]
P --> C["프로젝트 컨텍스트"]
P --> M["프로젝트 메모리"]
P --> T3["프로젝트 Task"]
P --> T4["프로젝트 Scheduled Task"]
C --> F["로컬 폴더"]
C --> CP["Chat 프로젝트"]
C --> U["URL"]
```

## 09. 당시 도해를 전역·프로젝트·태스크로 다시 읽기

문답 07　프로젝트 선택은 선택 사항이다. 같은 예약 실행도 독립 작업인지 프로젝트 소속인지에 따라 맥락이 달라진다.

```mermaid
flowchart TD
subgraph G["전역 · 공통 사용 환경"]
G1["Global Instructions"]
G2["Skills · Commands · Subagents"]
G3["Plugins · Connectors"]
end
subgraph P["프로젝트 · 선택적 업무 공간"]
P1["Project Instructions"]
P2["Project Memory"]
P3["Context"]
P4["Working Folder"]
P5["Scheduled Tasks"]
end
subgraph T["태스크 · 개별 실행 단위"]
T1["Prompt"]
T2["Working Folder"]
T3["Folder Instructions"]
T4["사용할 도구 선택"]
end
G --> P
G -->|"독립 작업"| T
P -->|"프로젝트 소속 작업"| T
P5 -->|"예약 실행"| T
```

## 10. 7월의 통합 · 프로젝트와 대화의 관계

문답 08　당시 데스크톱의 Chat과 Work가 공유하는 프로젝트와 별도로 관리하는 Codex의 맥락을 나누어 본다.

```mermaid
flowchart TD
A["ChatGPT Desktop"] --> B["ChatGPT"]
A --> C["Codex"]
B --> D["Chat"]
B --> E["Work"]
D --> F["ChatGPT Projects"]
E --> F
E --> G["Local Work"]
E --> H["Cloud Work"]
G --> I["로컬 파일 · 로컬 대화"]
H --> J["클라우드 파일 · 동기화 대화"]
C --> K["별도 프로젝트 · 대화 이력"]
```

## 11. 9월 개편 전 · Local Work와 Cloud Work

문답 08　두 환경에서 각각 작업을 조율하고 실행하던 방식을 비교한다.

```mermaid
flowchart TD
U["사용자"] --> W["ChatGPT Work"]
W --> L["Local Work"]
W --> C["Cloud Work"]
subgraph PC["사용자 컴퓨터"]
L --> L1["작업 조율"]
L1 --> L2["도구 실행"]
L2 --> L3["로컬 파일"]
end
subgraph CLOUD["OpenAI Cloud"]
C --> C1["작업 조율"]
C1 --> C2["도구 실행"]
C2 --> C3["클라우드 파일"]
end
```

## 12. 9월 개편 후 · 클라우드 조율과 실행 위치

문답 08　기기에서 요청한 작업을 클라우드가 조율한다. 승인된 작업은 로컬 도구에서도 실행할 수 있다.

```mermaid
flowchart TD
A["Desktop"] --> O
B["Web"] --> O
C["Mobile"] --> O
subgraph CLOUD["OpenAI Cloud"]
O["작업 조율 · Orchestration"]
O --> E["Cloud Execution"]
E --> F["클라우드 파일 및 도구"]
end
subgraph PC["사용자 컴퓨터"]
L["Local Execution"]
L --> P["로컬 폴더"]
L --> T["Python · Shell · 개발 도구"]
L --> D["데스크톱 앱"]
end
O <-->|"승인된 로컬 작업"| L
```

## 13. ChatGPT Work의 전역 설정부터 저장소까지

문답 08　앞선 Claude 도해와 같은 관점에서 대화 당시의 기능을 재배치했다. 실행 장소와 파일이 보관되는 장소는 각각 확인한다.

```mermaid
flowchart TD
subgraph G["전역 · 계정"]
G1["Custom Instructions"]
G2["Memory"]
G3["Skills · Plugins · Apps"]
G4["Computer History"]
end
subgraph P["프로젝트"]
P1["ChatGPT Project"]
P2["Local Project"]
P1 --> P3["지침 · 메모리 · Sources"]
P2 --> P4["기본 폴더 · 보조 폴더"]
end
subgraph T["대화 및 업무"]
T1["Prompt · Conversation"]
T2["Reasoning Effort"]
T3["Tools · Subagents"]
T4["Scheduled Tasks"]
end
subgraph E["실행 환경"]
E1["Cloud"]
E2["Local"]
end
subgraph S["저장소"]
S1["Library · Space"]
S2["Local Folder"]
S3["외부 서비스"]
end
G --> P
G -->|"독립 업무"| T
P -->|"프로젝트 업무"| T
T --> E
E --> S
```

## 14. 클라우드의 실행 요청과 로컬의 결과 반환

문답 09　Python과 Shell이 로컬 파일을 처리한 뒤, 다음 판단에 필요한 실행 결과를 조율하는 쪽으로 돌려준다.

```mermaid
flowchart TD
subgraph Cloud["OpenAI Cloud"]
A["LLM 추론"]
B["Orchestration<br/>계획·판단·진행 관리"]
C["대화 이력·컨텍스트"]
D["Cloud Storage"]
A <--> B
B <--> C
B <--> D
end
subgraph Local["사용자 컴퓨터"]
E["Local Executor"]
F["Python · Shell"]
G["Local Storage"]
E --> F
F <--> G
end
B -->|"실행 요청"| E
E -->|"실행 결과 반환"| B
```

## 15. 조율 기능을 내 컴퓨터에 둘 때

문답 10　모델은 클라우드에 있고 업무 진행과 문맥, 도구 실행은 사용자 컴퓨터에서 관리하는 경우다.

```mermaid
flowchart TD
subgraph Cloud["Cloud"]
A["LLM"]
end
subgraph PC["사용자 컴퓨터"]
B["Orchestration"]
C["Context Management"]
D["Memory"]
E["Tool Execution"]
F["Storage"]
B --> C
B --> D
B --> E
E --> F
end
B <--> A
```

## 16. 조율 기능은 클라우드에, 필요한 실행은 내 PC에

문답 10　내부망과 로컬 앱에 접근하는 일은 연결된 PC가 맡고, 예약과 업무 진행은 클라우드가 관리하는 구조다.

```mermaid
flowchart TD
subgraph Cloud["Cloud"]
A["LLM"]
B["Orchestration"]
C["Context Management"]
D["Memory"]
E["Cloud Execution"]
F["Cloud Storage"]
G["Scheduler"]
A <--> B
B --> C
B --> D
B --> E
E --> F
G --> B
end
subgraph PC["사용자 컴퓨터"]
H["Local Executor"]
I["Local Files"]
J["Local Apps"]
K["Private Network"]
H --> I
H --> J
H --> K
end
B <-->|"실행 요청 · 결과 반환"| H
```

## 17. 통합 전 · 사용자가 먼저 작업 방식을 선택

문답 11　요구를 설명하기 전, 어느 기능을 열어야 하는지부터 사용자가 판단한다.

```mermaid
flowchart TD
A["사용자의 요구사항"] --> B{"어떤 기능을 사용해야 하지?"}
B --> C["Chat"]
B --> D["Cowork / Work"]
B --> E["Code / Codex"]
C --> F["질문과 답변"]
D --> G["업무 위임과 실행"]
E --> H["프로그램 개발"]
```

## 18. 통합 후 · 자연어 요청에서 필요한 작업으로

문답 11　사용자가 원하는 일을 먼저 설명하면 같은 대화에서 필요한 추론과 실행을 이어 갈 수 있다.

```mermaid
flowchart TD
A["사용자의 자연어 요청"] --> B["AI의 의도 및 업무 판단"]
B --> C["일반 대화"]
B --> D["심층 추론"]
B --> E["도구 호출"]
B --> F["다단계 업무 수행"]
B --> G["결과물 생성"]
```

## 19. 대화와 판단, 실행과 검토의 반복

문답 11　검토하면서 생긴 질문이 다음 대화를 시작한다.

```mermaid
flowchart LR
A["대화"] --> B["판단"]
B --> C["실행"]
C --> D["검토"]
D --> A
```

## 20. 대화와 업무가 공유하는 컨텍스트

문답 11　개인 지침, 프로젝트 자료, 지금까지의 결정이 같은 맥락에 모인다. 작업 결과가 다음 판단의 자료가 된다.

```mermaid
flowchart TD
A["사용자 지침 및 메모리"] --> C["업무 컨텍스트"]
B["프로젝트 지침 및 참고자료"] --> C
D["현재까지의 대화와 의사결정"] --> C
C --> E["대화 및 추론"]
C --> F["업무 계획 및 실행"]
F --> G["실행 결과"]
G --> C
```

## 21. 의도를 파악하고 실행 결과를 다시 검증하는 과정

문답 11　통합된 사용 경험을 설명하기 위한 개념도다. 특정 제품의 비공개 내부 구현을 나타내지는 않는다.

```mermaid
flowchart TD
U["User Input"] --> I["Intent Recognition"]
I --> R["Routing and Orchestration"]
R --> A["직접 답변"]
R --> B["심층 추론"]
R --> C["정보 검색"]
R --> D["도구 실행"]
R --> E["복수 에이전트"]
D --> F["실행 결과 검증"]
E --> F
F --> R
```

## 22. 질문을 하던 사용자가 반복 업무를 위임하기까지

문답 11　처음에는 한 가지를 묻다가 분석과 결과물 제작을 거쳐 반복 업무까지 맡길 수 있다.

```mermaid
flowchart TD
A["질문하는 사용자"] --> B["조사와 분석을 요청하는 사용자"]
B --> C["결과물 제작을 요청하는 사용자"]
C --> D["업무를 위임하는 사용자"]
D --> E["반복 업무를 위임하는 사용자"]
E --> F["AI와 지속적으로 협업하는 사용자"]
```

## 23. 개인 비서와 여러 에이전트가 이어받는 프로젝트

문답 12　한 에이전트가 끝낸 일을 다른 에이전트가 이어받을 수 있도록 요청과 실행 결과, 현재 상태의 위치를 정한다.

```mermaid
flowchart TD
H["Human"]
H --> P["개인 비서 에이전트"]
P --> F["공통 프로젝트 저장소"]
F <--> A["Claude"]
F <--> B["ChatGPT"]
F <--> C["Claude Code"]
F <--> D["Codex"]
F <--> E["Hermes · OpenClaw"]
F --> S["REQ · RES · status.md"]
```

## 24. 사람이 정의한 업무와 에이전트의 협업

문답 13　사람이 업무의 조건을 정한다. 업무·코딩 에이전트는 결과를 만들고 퍼스널 에이전트는 후속 판단을 요청한다.

```mermaid
flowchart TD
H["Human<br/>업무를 이해하고 정의한다"]
A["AI Project Starter Template<br/>업무 컨텍스트 구조화"]
B["Harness Engineering<br/>에이전트 팀과 스킬 구성"]
C["Workspace Standards<br/>공통 규칙과 품질 관리"]
D["업무·코딩 에이전트<br/>위임받은 업무 수행"]
E["퍼스널 에이전트<br/>진행 확인·보고·후속 조치"]
H --> A
A --> B
A --> C
B --> D
C --> D
D -->|"수행 결과 및 상태"| E
E -->|"의사결정 요청"| H
H -->|"승인 및 피드백"| E
E -->|"후속 업무 위임"| D
```

## 25. 원칙에서 검수 기준까지, 보완과 승인

문답 14　업무를 수행하기 전에 무엇이 합격인지 정해 둔다. 기준을 충족하지 못하면 절차로 되돌아간다.

```mermaid
flowchart TD
A["Principles<br/>원칙 · 판단의 방향"]
B["Rules<br/>규칙 · 행동의 제약"]
C["Skills<br/>절차 · 수행 방법"]
D["Criteria<br/>기준 · 품질 검증"]
E["Output<br/>결과물"]
A --> B
A --> D
B --> C
C --> E
E --> D
D -->|"미충족 · 보완"| C
D -->|"충족"| F["완료 및 승인"]
```

## 26. 업무를 설계하는 사람과 실행을 이어받는 에이전트

문답 14　지침과 기초 자료를 준비한 사람에게 결과와 후속 판단이 돌아오고, 피드백이 다시 업무 설계에 반영된다.

```mermaid
flowchart TD
subgraph H["Human · 업무 설계"]
A["Input<br/>기초자료"]
B["Principles<br/>원칙"]
C["Rules<br/>규칙"]
D["Skills<br/>절차"]
E["Criteria<br/>기준"]
end
H --> F["AGENTS.md<br/>업무 수행 지침"]
F --> G["업무·코딩 에이전트"]
G --> I["Workflow<br/>REQ · RES"]
G --> J["_workspace<br/>작업 및 상태 관리"]
G --> K["Output<br/>결과물"]
J --> L["퍼스널 에이전트"]
L --> M["Human<br/>검토·판단·승인"]
K --> M
M -->|"피드백 및 업무 개선"| H
```

## 27. 기존 방식 · 처리 결과와 대화 응답을 따로 작성

문답 18　같은 작업을 두고 문서에 적을 내용과 대화창의 답변을 따로 생성하면 표현이 달라질 수 있다.

```mermaid
flowchart TD
A["사용자 요청"] --> B["AI 작업 수행"]
B --> C["AI가 처리 결과 작성"]
B --> D["AI가 대화창 응답 작성"]
C --> E["REQ 문서 하단"]
D --> F["터미널 또는 대화창"]
```

## 28. Hook 방식 · 확정된 응답에서 기록을 분기

문답 18　최종 응답을 한 번 생성한 후 그 본문을 저장하는 후속 버전 제안이다. 응답 종료와 업무 완료는 별도로 판정한다.

```mermaid
flowchart TD
A["사용자 요청"] --> B["AI 작업 수행"]
B --> C["AI 최종 응답 생성"]
C --> D["터미널 또는 대화창"]
C --> E["Hook 이벤트"]
E --> F["스크립트가 응답 원문 저장"]
F --> G["RES 문서"]
```

## 29. 처리 결과 자체를 최종 응답으로 사용할 때

문답 19　검수 결과를 포함한 응답을 사용자에게 전달하면서 추후 Hook으로 같은 내용을 보관하는 안이다.

```mermaid
flowchart TD
A["REQ 업무 요청"] --> B["에이전트 업무 수행"]
B --> C["검수 기준에 따른 확인"]
C --> D["Process & Result 형식의 최종 응답"]
D --> E["대화창·터미널"]
D --> F["Hook 원문 저장"]
F --> G["RES 문서"]
```

## 30. 복제본으로 이어서 할까, 처음부터 할까?

문답 21　복제본의 실행 이력을 비우면 요청서를 다시 쓸 필요가 없다. 독립 비교를 위해 이전 답안과 상태도 별도로 분리한다.

```mermaid
flowchart TD
A["기존 프로젝트"] --> B["프로젝트 폴더 복제"]
B --> C{"어떤 목적인가?"}
C -->|"이어서 수행"| D["실행 이력 유지"]
C -->|"처음부터 재수행"| E["실행 이력 제거"]
D --> F["기존 작업 상태에서 계속"]
E --> G["동일한 요청으로 새로 시작"]
```

## 31. 요청·실행 이력·작업 자료·메모리·산출물

문답 21　이 그림은 이때 사용한 ‘중간 산출물’이라는 표현을 유지한다. 다음 문답에서는 drafts의 의미를 AI가 일하는 작업실로 넓힌다.

```mermaid
flowchart TD
A["workflow<br/>업무 요청"] --> B["AI 업무 수행"]
B --> C["_workspace/drafts<br/>중간 산출물"]
C --> B
B --> D["workflow/history<br/>실행 이력"]
B --> E["output<br/>최종 산출물"]
D --> F["_workspace/memory<br/>작업 메모리"]
F --> G["다음 업무 수행"]
G --> B
```

## 32. AGENTS.md에 원칙을 두는 구조

문답 24　공통 원칙이 규칙·절차·기준을 이끈다. 수행에는 규칙과 절차가, 검수에는 기준이 적용된다.

```mermaid
flowchart TD
A["AGENTS.md<br/>원칙 · Principle"]
A --> B["rules/<br/>규칙 · Rule"]
A --> C["skills/<br/>절차 · Procedure"]
A --> D["criteria/<br/>기준 · Criteria"]
B --> E["업무 수행"]
C --> E
D --> F["결과 검수"]
E --> F
F --> G["최종 산출물"]
```

## 33. 기존 규칙이 SQLite 선택을 유도한 순서

문답 27　축적·조회·수정만으로 저장 기술을 정하면 이후의 복잡한 관계 질의를 기존 구조에 계속 덧붙이게 된다.

```mermaid
flowchart TD
A["온톨로지·지식 그래프 구현 요청"] --> B{"데이터를 축적하고<br/>조회·수정하는가?"}
B -->|Yes| C["SQLite 선택"]
C --> D["테이블 설계"]
D --> E["관계 표현 및 탐색 구현"]
E --> F["복잡한 요구 발생"]
F --> G["기존 구조에 기능 추가"]
G --> F
```

## 34. 업무 질문과 대표 사례로 저장 기술을 선택

문답 27　개념과 관계, 질의, 운영 요구를 정의한 뒤 같은 업무 시나리오로 각 구성을 검증한다.

```mermaid
flowchart TD
A["온톨로지·지식 그래프 구현 요청"] --> B["업무 목적과 핵심 질문 정의"]
B --> C["개념·관계·제약조건 설계"]
C --> D["질의·추론·검증 요구 분석"]
D --> E["운영 환경과 변경 가능성 분석"]
E --> F["아키텍처 대안 비교"]
F --> G["SQLite 등 관계형 저장"]
F --> H["Neo4j 등 속성 그래프"]
F --> I["RDF·OWL·SHACL 등"]
G --> J["대표 업무 시나리오 검증"]
H --> J
I --> J
J --> K["기술 선택 및 설계서 작성"]
K --> L["구현"]
```

## 35. 설계서와 실제 결과물을 함께 갱신하는 과정

문답 27　설계서를 기준으로 구현하고 검증한다. 실제로 채택한 구조가 달라지면 설계서에 되돌려 반영한다.

```mermaid
flowchart TD
A["AGENTS.md<br/>원칙"] --> D["설계"]
B["rules/<br/>규칙"] --> D
C["skills/<br/>절차"] --> D
E["criteria/<br/>기준"] --> D
F["input/<br/>기초자료"] --> D
G["workflow/<br/>업무 요청"] --> D
D --> H["blueprints/<br/>설계서"]
H --> I["구현·작성"]
I --> J["검증"]
E --> J
J --> K["codebase/<br/>프로그램"]
J --> L["output/<br/>최종 산출물"]
J --> M["설계서 현행화"]
M --> H
```

## 36. 같은 현장표에서 나온 35%와 50%

문답 27　같은 20곳 중 유료 가동 7곳은 35%다. 시험 운전 3곳을 포함한 도입률은 50%다. 경영 판단선 40%와 비교할 값은 유료 가동률이다.

```mermaid
flowchart TD
A["현장 확인표<br/>20개 거래처"] --> B["유료 가동 7곳"]
A --> C["시험 운전 3곳"]
B --> D["상용 가동률 35%"]
B --> E["시험 포함 도입률 50%"]
C --> E
D --> F["영업 확대 여부 판단"]
G["경영 판단선 40%"] --> F
F --> H["선별 실증 우선 권고"]
E --> I["공급사 발표와 차이 설명"]
D --> I
```

## 37. “초안 작성해”에 앞서 사람이 준비한 것

문답 28　목차와 두 페르소나, 기초 자료를 바탕으로 설계하고 초안까지 작성한다. 사용자에게 전달할 초안은 output에 둔다.

```mermaid
flowchart TD
A["사람이 준비한 Context"]
A --> B["목차.md"]
A --> C["작가 페르소나.md"]
A --> D["독자 페르소나.md"]
A --> E["input 기초자료"]
B --> F["Blueprint 작성"]
C --> F
D --> F
E --> F
F --> G["기획서 초안 작성"]
G --> H["검수 기준 적용"]
H --> I["output 기획서 초안"]
F --> J["blueprints 기획서 설계서"]
```

## 38. 산출물과 적용한 맥락을 함께 평가하는 순환

문답 30　결과물과 실제 반영한 컨텍스트를 대조한 후 다음 업무에 사용할 자료와 지침을 고친다.

```mermaid
flowchart TD
A["Context 준비"] --> B["업무 위임"]
B --> C["AI 업무 수행"]
C --> D["Output<br/>산출물 확인"]
C --> E["Applied Context<br/>적용 맥락 확인"]
D --> F["사람의 평가"]
E --> F
F --> G["Context 개선"]
G --> A
```

