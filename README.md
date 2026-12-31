# ai-project-template

**ai-project-template(APT)는 AI 에이전트와 함께 일할 때 쓰는 프로젝트 폴더 템플릿입니다.**

목표와 자료를 둘 곳, AI에게 맡긴 일과 결과를 남길 양식이 준비돼 있습니다. 새 대화를 시작하거나 도구를 바꿨을 때 지난 결정과 확인한 내용을 파일에서 찾아 이어갈 수 있습니다. 프로젝트 폴더의 파일을 읽고 쓰는 AI 에이전트와 함께 사용합니다.

## 시작하기

저장소 첫 화면의 초록색 **Code** 버튼에서 **Download ZIP**을 고르거나 [바로 받아](https://github.com/simmany/ai-project-template/archive/refs/heads/main.zip) 압축을 풉니다. `AGENTS.md`가 바로 보이는 폴더의 이름을 프로젝트 이름으로 바꿉니다.

프로젝트마다 폴더 하나를 사용합니다. 기록이 섞이지 않도록 다른 APT 프로젝트 바깥에 둡니다. 사용하시는 에이전트에서 이 폴더를 열고 이렇게 시작해 보세요.

> AGENTS.md를 먼저 읽고, (맡길 일)을 진행해 줘.

괄호 자리에 맡길 일을 적습니다.

목표는 [PROJECT.md](PROJECT.md), 계속 지킬 설계는 [design/](design/README.md), 원자료는 `input/`에 둘 수 있습니다. 대화에서 바로 시작해도 됩니다. 매번 꼭 읽어야 하는 파일만 `PROJECT.md`에 경로와 적용할 때를 적어 두세요. 이번에만 필요하면 요청에서 지정해도 됩니다.

업무 요청과 결과는 `workflow/`에, 전달본은 `output/`에 남습니다. `_workspace/`는 에이전트의 작업실이고 `.apt/`에는 공통 운영 파일이 있습니다. 다른 곳으로 복사할 때는 숨김 폴더도 포함해 주세요. 복사한 폴더에서 에이전트가 `.apt/rules/design.md`와 `.apt/templates/REQ-TEMPLATE.md`를 열 수 있는지 확인하세요.

## 더 보기

- [단계별 안내](https://github.com/simmany/ai-project-template-help/tree/v1.13.1) — 처음이라면 1단계부터 따라 합니다. 2단계까지만 해도 쓸 수 있습니다.
- [폴더 구성](https://github.com/simmany/ai-project-template-help/blob/v1.13.1/step1_open-folder.md#폴더-구성) · [`PROJECT.md` 쓰는 법](https://github.com/simmany/ai-project-template-help/blob/v1.13.1/brief.md) · [막혔을 때](https://github.com/simmany/ai-project-template-help/blob/v1.13.1/troubleshooting.md) · [용어 정리](https://github.com/simmany/ai-project-template-help/blob/v1.13.1/glossary.md)
- 쓰던 폴더에는 덮어쓰지 않습니다. [이전 판에서 옮기기](https://github.com/simmany/ai-project-template-help/blob/v1.13.1/migration.md)를 봅니다.

## 버전과 라이선스

- 지금 버전은 v1.13.1입니다. 바뀐 내용은 [릴리스](https://github.com/simmany/ai-project-template/releases)에 있습니다.
- MIT 라이선스입니다. 전문은 [LICENSE](LICENSE)에 있습니다. 저작권자: Su-Ho Yoo
