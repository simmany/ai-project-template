# Python 스크립트 — 파일을 넣으면 파일이 나오는 것

[코딩 규칙](../coding.md)에서 기술을 선택한 뒤에 참고한다.

- **적용 조건**　입출력과 실행 주체를 확인했고 Python 일괄 처리 방식이 적절하다.
- **다시 검토할 때**　정기 실행, 중복 방지, 공동 갱신, 오류 복구가 필요해지면 누가 언제 다시 실행할지 설계한다.
- **확인할 증거**　이전 결과를 남기고 정상 0건과 필수 열 누락을 구별한다. [코드 검수 기준](../../criteria/coding.md)과 함께 사용한다.

`clean_notices.py` — 제목이 빈 행을 빼고 제목 앞뒤 공백을 정리한다.

```python
"""공고 CSV에서 제목이 빈 행을 빼고 제목 앞뒤 공백을 정리해 저장한다.

실행: python clean_notices.py ../../input/notices.csv ../../output/notices_clean_v1.0.0.csv
"""
import csv
import io
import sys
from pathlib import Path

REQUIRED_COLUMNS = ["title"]


def decode(raw):
    """UTF-8이 아니면 한국어 엑셀 CSV(cp949)로 읽는다."""
    for encoding in ("utf-8-sig", "cp949"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise ValueError("파일 인코딩을 알 수 없습니다")


def parse_csv(raw):
    """CSV 바이트를 (열 이름 목록, 행 목록)으로 바꾼다. Flask에서도 쓴다."""
    reader = csv.DictReader(io.StringIO(decode(raw), newline=""), strict=True)
    try:
        names = reader.fieldnames or []
        if any(not k.strip() for k in names) or len(set(names)) != len(names):
            raise ValueError("빈 열 이름이나 중복된 열 이름이 있습니다")
        rows = list(reader)
        if any(None in row or None in row.values() for row in rows):
            raise ValueError("행마다 열 개수가 다른 CSV입니다")
        return names, rows
    except csv.Error as exc:
        raise ValueError("CSV 형식을 확인하세요") from exc


def clean(fieldnames, rows):
    """실제 처리. Flask에서도 이 함수를 그대로 가져다 쓴다."""
    missing = [c for c in REQUIRED_COLUMNS if c not in fieldnames]
    if missing:
        raise ValueError(f"필수 열이 없습니다: {', '.join(missing)}")
    result = []
    for row in rows:
        title = (row.get("title") or "").strip()
        if title:
            result.append({**row, "title": title})
    return result


def write_csv(path, fieldnames, rows):
    # 0행이어도 헤더만 있는 새 파일을 써서 이전 결과가 남지 않게 한다
    with open(path, "x", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main(src, dst):
    fieldnames, rows = parse_csv(Path(src).read_bytes())
    result = clean(fieldnames, rows)
    write_csv(dst, fieldnames, result)
    print(f"{len(result)}행 저장: {dst}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("사용법: python clean_notices.py <입력.csv> <출력.csv>")
        sys.exit(1)
    try:
        main(sys.argv[1], sys.argv[2])
    except (ValueError, OSError) as e:
        print(f"오류: {e}")
        sys.exit(1)
```

- 처리 함수(`parse_csv`, `clean`)와 실행부(`main`)를 나눈다. `flask.md`의 Flask가 이 함수를 그대로 가져다 쓴다.
- 예시 명령은 Git 없이 첫 전달본을 쓰는 경우다. 0행이면 헤더만 있는 파일을 새로 쓰고, 필수 열이 없으면 파일을 쓰지 않고 오류로 끝낸다.
- 비밀 키가 필요한 수집 스크립트도 서버 없이 된다. 키는 `python-env.md`처럼 `.env`에서 읽는다.

- 기존 출력 경로가 있으면 오류로 멈춘다. Git 없이 누락 행을 정정했다면 `notices_clean_v1.0.1.csv`를 새로 쓴다. 재실행만으로 번호를 올리지 않는다.
- Git으로 관리하면 작업실의 빈 경로에 먼저 생성한다. 검증 후 [버전 관리 규칙](../versioning.md)에 따라 기존 커밋과 작업 상태를 확인하고, `output/notices_clean.csv`에 반영해 같은 경로의 이력을 남긴다.
