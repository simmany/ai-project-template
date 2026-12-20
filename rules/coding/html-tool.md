# HTML 도구 — 한 장으로 끝나는 것

[코딩 규칙](../coding.md)에서 기술을 선택한 뒤에 참고한다.

- **적용 조건**　사용자가 브라우저에서 자기 파일을 열어 검색하고 결과를 내려받는 방식으로 충분하다.
- **다시 검토할 때**　중앙 원본, 접근 통제, 공동 편집, 예약 실행 또는 공용 비밀값이 필요해지면 경계를 다시 정한다.
- **확인할 증거**　화면과 다운로드 행 수·순서, 정상 0건, 잘못된 입력 이후 이전 내용이 남지 않는지 확인한다. [코드 검수 기준](../../criteria/coding.md)과 함께 사용한다.

`index.html` — CSV를 열어 표로 보고, 검색어로 거르고, 결과를 CSV로 내려받는다.

```html
<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<title>CSV 보기·거르기·내려받기</title>
<style>
  body { font-family: sans-serif; margin: 24px; }
  .bar { display: flex; gap: 8px; align-items: center; margin-bottom: 12px; }
  table { border-collapse: collapse; }
  th, td { border: 1px solid #ccc; padding: 4px 8px; }
  th { background: #f3f3f3; }
  #message { color: #b00020; }
</style>
</head>
<body>
  <h1>CSV 보기·거르기·내려받기</h1>
  <div class="bar">
    <input type="file" id="file" accept=".csv">
    <input type="search" id="keyword" placeholder="검색어">
    <button id="download" disabled>결과 CSV 내려받기</button>
    <span id="count"></span>
  </div>
  <p id="message"></p>
  <table id="table"></table>

<script>
let header = [];
let rows = [];

// UTF-8이 아니면 한국어 엑셀 CSV(cp949)로 읽는다
function decode(buffer) {
  for (const encoding of ["utf-8", "euc-kr"]) {
    try {
      return new TextDecoder(encoding, { fatal: true }).decode(buffer);
    } catch { /* 다음 인코딩으로 읽어 본다 */ }
  }
  throw new Error("파일 인코딩을 알 수 없습니다.");
}

// 따옴표 안의 쉼표·줄바꿈까지 처리하는 작은 CSV 파서. 빈 줄은 건너뛴다
function parseCSV(text) {
  const result = [];
  let row = [];
  let field = "";
  let quoted = false;
  let closed = false; // 따옴표로 감싼 필드가 방금 닫혔다
  const endRow = () => {
    if (row.length > 0 || field !== "" || closed) { row.push(field); result.push(row); }
    row = []; field = ""; closed = false;
  };
  text = text.replace(/^\uFEFF/, "");
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quoted) {
      if (c === '"' && text[i + 1] === '"') { field += '"'; i++; }
      else if (c === '"') { quoted = false; closed = true; }
      else field += c;
    } else if (c === ",") { row.push(field); field = ""; closed = false; }
    else if (c === "\n" || c === "\r") { if (c === "\r" && text[i + 1] === "\n") i++; endRow(); }
    else if (closed) throw new Error("닫는 따옴표 뒤에는 쉼표나 줄바꿈이 와야 합니다.");
    else if (c === '"' && field === "") quoted = true; // 필드 가운데의 따옴표는 글자로 둔다
    else field += c;
  }
  if (quoted) throw new Error("따옴표가 닫히지 않았습니다.");
  endRow();
  return result;
}

function toCSV(data) {
  const cell = (v) => (/[",\r\n]/.test(v) ? `"${v.replace(/"/g, '""')}"` : v);
  // 빈 값 하나뿐인 행은 ""로 쓴다 (빈 줄로 쓰면 다시 열 때 사라진다)
  return data.map((r) => r.map(cell).join(",") || '""').join("\r\n");
}

function filtered() {
  const keyword = document.querySelector("#keyword").value.trim();
  return keyword ? rows.filter((r) => r.some((v) => v.includes(keyword))) : rows;
}

function makeRow(values, tag) {
  const tr = document.createElement("tr");
  for (const v of values) {
    const cell = document.createElement(tag);
    cell.textContent = v; // 데이터는 textContent로 넣는다
    tr.append(cell);
  }
  return tr;
}

function render() {
  const visible = filtered();
  const table = document.querySelector("#table");
  if (header.length === 0) {
    table.replaceChildren();
    document.querySelector("#count").textContent = "";
    return;
  }
  table.replaceChildren(makeRow(header, "th"), ...visible.map((r) => makeRow(r, "td")));
  document.querySelector("#count").textContent = `${visible.length} / ${rows.length}행`;
}

document.querySelector("#file").addEventListener("change", async (event) => {
  const file = event.target.files[0];
  if (!file) return;
  let data = [];
  try {
    data = parseCSV(decode(await file.arrayBuffer()));
    if (data.length && (data[0].some(x => !x.trim()) ||
        new Set(data[0]).size !== data[0].length ||
        data.some(r => r.length !== data[0].length))) {
      throw new Error("열 이름과 행별 열 수를 확인하세요.");
    }
  } catch (err) {
    header = []; rows = [];
    document.querySelector("#download").disabled = true;
    document.querySelector("#message").textContent = err.message;
    render();
    return;
  }
  // 새 파일을 열면 이전 내용은 지운다
  [header = [], ...rows] = data;
  document.querySelector("#message").textContent = data.length === 0 ? "빈 파일입니다." : "";
  document.querySelector("#download").disabled = data.length === 0;
  render();
});

document.querySelector("#keyword").addEventListener("input", render);

document.querySelector("#download").addEventListener("click", () => {
  // 맨 앞의 \uFEFF(BOM)는 엑셀에서 한글이 깨지지 않게 한다
  const csv = "\uFEFF" + toCSV([header, ...filtered()]);
  const url = URL.createObjectURL(new Blob([csv], { type: "text/csv" }));
  const a = document.createElement("a");
  a.href = url;
  a.download = "result_" + Date.now() + ".csv";
  a.click();
  URL.revokeObjectURL(url);
});
</script>
</body>
</html>
```

- 파일을 더블클릭하면 서버 없이 열린다. 외부 JS 라이브러리가 필요하면 CDN 대신 `vendor/`에 파일로 받아 둔다 (사내망 대비).
- 내려받은 CSV는 브라우저의 다운로드 폴더로 간다. 프로젝트의 `output/`에 자동으로 저장되지 않는다.
- 페이지가 `fetch()`로 데이터 파일을 읽어야 하면 페이지와 데이터 파일을 `static/`에 두고 아래처럼 연다. 앱 폴더 전체를 열면 `.env`와 `db/`까지 보이므로 그렇게 열지 않는다.

```
python -m http.server 8000 --bind 127.0.0.1 --directory static
```

브라우저에서 내려받는 시각별 파일은 검토용이다. 이를 `output/`에 전달본으로 추가할 때는 [버전 관리 규칙](../versioning.md)을 적용한다.
