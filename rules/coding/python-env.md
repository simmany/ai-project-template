# Python 실행 환경

[코딩 규칙](../coding.md)에서 기술을 선택한 뒤에 참고한다.

- **적용 조건**　Python을 쓰기로 정하고 대상 운영체제와 필요한 버전 및 의존성을 확인했다.
- **다시 검토할 때**　시스템 Python 버전과 요구 버전이 다르면 호환 수정, 격리 환경, 이미 설치된 다른 버전을 비교한 뒤 설치 필요성을 설명한다.
- **확인할 증거**　선택한 인터프리터로 필요한 모듈을 불러오고 안내한 실행 경로를 재현한다. [코드 검수 기준](../../criteria/coding.md)과 함께 사용한다.

아래는 새 앱에서만 사용할 예다. 기존 환경과 잠금 파일이 있으면 그 방법을 따른다. 외부 의존성이 없으면 표준 라이브러리만으로도 충분하다. `python`은 선택한 환경의 명령으로 바꾼다.

**macOS·Linux**

```sh
cd codebase/notice-cleaner
python3 --version
python3 -m venv .venv
. .venv/bin/activate
```

**Windows PowerShell**

```powershell
Set-Location codebase/notice-cleaner
py -3 --version
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

활성화가 어려우면 `.venv` 안의 실행 파일을 직접 지정한다. 새 가상환경에서 Flask가 필요한 경우에만 `python -m pip install flask`를 실행한다. 기존 의존성 파일이 있으면 프로젝트에 맞게 `python -m pip install -r requirements.txt` 등을 사용한다. 설치한 버전은 새 파일로 기록하고 기존 선언을 보존한다.

필요할 때만 `python-dotenv`로 로컬 환경 파일을 읽는다. 예시는 값이 환경에 이미 주어진 경우를 함께 지원한다.

```python
import os
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.environ["API_KEY"]
```

키를 화면·소스·로그에 넣지 않는다. `.env`, `.venv/`, 운영 데이터는 버전 관리에서 제외한다. 환경 구성 도구는 [tools/setup](../../tools/setup/README.md)을 참조한다.
