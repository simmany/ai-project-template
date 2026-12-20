# SQLite 예제 · 공고와 상태 저장

[코딩 규칙](../coding.md)에서 기술을 선택한 뒤에 참고한다.

- **적용 조건**　대표 질의와 반례를 확인하고 파일 기반 내장 DB를 선택했다. 아래 위치와 스키마는 이 앱의 예시다.
- **다시 검토할 때**　다중 쓰기, 가변 길이 관계, 추론, 운영 백업 및 가용성 요구가 달라지면 대안을 같은 조건으로 다시 비교한다.
- **확인할 증거**　재시작 후 보존, 없는 ID, 변경 거부 시 원래 상태, 복구 방법을 확인한다. [코드 검수 기준](../../criteria/coding.md)과 함께 사용한다.

`db/schema.sql`

```sql
CREATE TABLE IF NOT EXISTS notices (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT '접수',
  updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
```

`flask.md`에 있는 `app.py`의 `app = Flask(...)` 아래에 DB 함수를 더한다.

```python
import os
import sqlite3

from flask import g

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "db", "app.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "db", "schema.sql")
STATUSES = ["접수", "검토중", "완료"]


def init_db():
    conn = sqlite3.connect(DB_PATH)
    with open(SCHEMA_PATH, encoding="utf-8") as f:
        conn.executescript(f.read())
    conn.close()


def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()
```

조회·등록·상태 수정 API. SQL 값은 반드시 `?` 자리에 넘긴다.

```python
@app.get("/api/notices")
def list_notices():
    rows = db().execute("SELECT * FROM notices ORDER BY id DESC").fetchall()
    return jsonify([dict(r) for r in rows])


@app.post("/api/notices")
def create_notice():
    data = request.get_json(silent=True) or {}
    if not isinstance(data, dict) or not isinstance(data.get("title"), str):
        return jsonify(error="title 문자열이 필요합니다"), 400
    title = data["title"].strip()
    if not title:
        return jsonify(error="title 값이 필요합니다"), 400
    cur = db().execute("INSERT INTO notices (title) VALUES (?)", (title,))
    db().commit()
    return jsonify(id=cur.lastrowid), 201


@app.patch("/api/notices/<int:notice_id>")
def update_notice(notice_id):
    data = request.get_json(silent=True) or {}
    status = data.get("status") if isinstance(data, dict) else None
    if status not in STATUSES:
        return jsonify(error=f"status는 {', '.join(STATUSES)} 중 하나여야 합니다"), 400
    cur = db().execute(
        "UPDATE notices SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (status, notice_id),
    )
    db().commit()
    if cur.rowcount == 0:
        return jsonify(error="없는 공고입니다"), 404
    return jsonify(ok=True)
```

원래 실행부를 아래 코드로 교체해 모든 라우트 뒤에 둔다. `db/` 안에 `schema.sql`을 먼저 준비한다.

```python
if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5001, debug=False)
```

- 스크립트에서 SQLite를 쓸 때도 같다. `sqlite3.connect("db/app.db")`로 열고, 값은 `?` 자리에 넘긴다.
