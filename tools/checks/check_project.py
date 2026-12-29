"""Read-only check of one APT project, using only Python's standard library."""
import re
from datetime import date
from pathlib import Path
from posixpath import normpath

ROOT = Path(__file__).resolve().parents[2]
REQ = re.compile(r"(\d{4}-\d{2}-\d{2})_REQ-(\d{3,})(?: .+)?\.md$")
RES = re.compile(r"(\d{4}-\d{2}-\d{2})_RES-(\d{3,})\.md$")
# REQ의 절. 첫 이름이 지금 것이고, 둘째는 v1.11까지 쓰던 이름이다. 기준과 설계는 선택이고 자리를 따지지 않는다.
SECTIONS = [("# 목표 (Objective)",), ("# 기준 (Criteria)",), ("# 설계 (Architecture)",),
            ("# 컨텍스트 (Context)", "# 참고 자료 (Context)"),
            ("# 지시사항 (Instruction)", "# 요청 사항 (Instruction)")]
NEEDED = {0, 3, 4}
INLINE = re.compile(r"# (처리 결과|AI Response|RES)\b")  # REQ 끝에 결과를 적던 예전 방식
APPLIED = "### 적용한 컨텍스트 (Applied Context)"
FIELDS = [APPLIED, "### 수행 내용", "### 주요 판단과 이유", "### 처리 결과",
          "### 결과물", "### 검증 결과", "### 남은 일"]
DATE = r"\d{4}-\d{2}-\d{2}"  # 이어 적은 기록의 제목에 붙는 날짜
DESIGN = "skills/architecture-design"  # v1.12.3부터 있는 스킬. 흔적이 하나도 없는 예전 프로젝트에서는 보지 않는다
DESIGN_FILES = ["SKILL.md", "references/README.md", "references/run-and-deliver.md",
                "references/results.md", "references/state.md"]


def visible(text):
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    fence = None
    for line in text.splitlines():
        if fence is not None:
            if line.strip().startswith(fence):
                fence = None
        elif re.match(r"^ {0,3}(`{3,}|~{3,})", line):
            fence = re.match(r"^ {0,3}(`{3,}|~{3,})", line)[1]
        else:
            yield line.rstrip()


def numbered(lines):
    return [int(m[1]) for s in lines for m in [re.match(r"^(\d+)[.)](?:\s+\S|$)", s)] if m]


def registers(line):
    """등록 표의 첫 칸에 있는 링크가 설계 스킬을 가리키는가. 링크는 rules/skills.md가 있는 자리에서 읽는다."""
    cell = re.sub(r"`[^`]*`", "", line.split("|")[1]) if re.match(r" {0,3}\|", line) else ""
    link = re.search(r"\[[^\]]*\]\(\s*<?([^\s<>)]+)", cell)
    return bool(link) and normpath("rules/" + link[1].split("#")[0]) == DESIGN + "/SKILL.md"


def check(root):
    errors, info = [], []
    def problem(path, message):
        errors.append(str(path.relative_to(root)) + " · " + message)

    required = ["AGENTS.md", "CLAUDE.md", "PERSONAL-AGENT.md",
                "workflow/REQ-TEMPLATE.md", "workflow/RES-TEMPLATE.md",
                "_workspace/memory/status.md", "rules/workflow.md", "rules/skills.md",
                "rules/coding.md", "skills/prd-interview/SKILL.md",
                "skills/document-interview/SKILL.md"]
    for name in required:
        if not (root / name).is_file():
            problem(root / name, "기본 파일을 찾지 못했습니다.")

    def shown(name):
        try:
            return list(visible((root / name).read_text(encoding="utf-8-sig")))
        except (OSError, UnicodeError):
            return []

    def mentions(name, words):
        return any(re.search(words, line) for line in shown(name))

    listed = any(map(registers, shown("rules/skills.md")))
    # 스킬을 넣은 흔적은 등록과 따로 본다. 잘못 적은 등록 행만 남아 있어도 흔적이다.
    traced = (mentions("rules/skills.md", r"(?<![\w-])architecture-design(?![\w-])") or mentions("rules/coding.md", DESIGN)
              or mentions("skills/prd-interview/SKILL.md", r"architecture-design/SKILL\.md"))
    if listed or traced or (root / DESIGN).is_dir():
        if not listed:
            problem(root / "rules/skills.md", "architecture-design 스킬이 등록되지 않았습니다. 표의 링크가 ../" + DESIGN + "/SKILL.md인지 확인하세요.")
        for name in DESIGN_FILES:
            if not (root / DESIGN / name).is_file():
                problem(root / DESIGN / name, "설계 스킬의 파일을 찾지 못했습니다.")

    def collect(folder, pattern, token):
        found = {}
        if not folder.is_dir():
            if token == "REQ" or folder.exists():
                problem(folder, "폴더를 확인하세요.")
            return found
        for path in sorted(folder.glob("*.md")):
            if path.is_symlink() or path.name.endswith(("-TEMPLATE.md", "_RESPONSE.md")):
                continue
            match = pattern.fullmatch(path.name)
            if not match:
                if "_REQ-" in path.name or "_RES-" in path.name:
                    problem(path, token + " 파일명과 위치를 확인하세요.")
                continue
            day, number = match.groups()
            try:
                date.fromisoformat(day)
                if int(number) == 0:
                    raise ValueError
            except ValueError:
                problem(path, "날짜 또는 번호가 올바르지 않습니다.")
                continue
            key = (day, int(number))
            if key in found:
                problem(path, "날짜와 번호가 겹칩니다.")
                continue
            try:
                found[key] = path, list(visible(path.read_text(encoding="utf-8-sig")))
            except (OSError, UnicodeError):
                problem(path, "읽을 수 없습니다.")
        return found

    reqs = collect(root / "workflow", REQ, "REQ")
    results = collect(root / "workflow" / "history", RES, "RES")
    for key, (path, _) in results.items():
        if key not in reqs:
            problem(path, "대응하는 REQ가 없습니다.")
    for key, (path, lines) in reqs.items():
        heads = [x for x, s in enumerate(lines) if s.startswith("# ")]
        known = [n for x in heads for n, names in enumerate(SECTIONS) if lines[x] in names]
        if [n for n in known if n in NEEDED] != sorted(NEEDED):
            problem(path, "REQ의 목표·컨텍스트·지시사항 절과 순서를 확인하세요. 옮겨 적은 글에 같은 제목이 있으면 코드 블록으로 감싸세요.")
        if any(INLINE.match(lines[x]) for x in heads):
            problem(path, "REQ 안에 이전 방식의 처리 결과가 있습니다. 이관 여부를 확인하세요.")
        start = next((x for x in heads if lines[x] in SECTIONS[-1]), None)
        if start is None:
            continue
        later = [x for x in heads if x > start] + [len(lines)]
        numbers, copied = numbered(lines[start+1:later[0]]), False
        for x, y in zip(later, later[1:]):  # 옮겨 적은 글의 제목 뒤로 번호가 이어지면 그것도 요청이다. 따로 둔 기준·설계 절의 번호는 아니다
            if INLINE.match(lines[x]):
                break
            copied = copied or lines[x] not in SECTIONS[1] + SECTIONS[2]
            more = numbered(lines[x+1:y])
            if copied and numbers and more[:1] == [numbers[-1] + 1]:
                numbers += more
        if not numbers or len(numbers) != len(set(numbers)) or 0 in numbers:
            problem(path, "요청 번호를 확인하세요.")
        recorded = set()
        if key in results:
            res, rows = results[key]
            if next((s for s in rows if s), "") != "# 처리 결과 (Process & Result)":
                problem(res, "처리 결과 제목을 확인하세요.")
            starts = [i for i, s in enumerate(rows) if s.startswith("## ")]
            if not starts:
                problem(res, "요청별 처리 기록이 없습니다.")
            for i, j in zip(starts, starts[1:] + [len(rows)]):
                hit = re.fullmatch(r"## 요청(\d+)", rows[i])
                again = re.match(r"## 요청(\d+)\D.*" + DATE, rows[i])
                if again and int(again[1]) in recorded:  # 날짜를 붙여 이어 적은 기록
                    if not any(s.strip() and not s.startswith("#") for s in rows[i+1:j]):
                        problem(res, rows[i] + " · 이어 적은 내용이 없습니다.")
                    continue
                if not hit or int(hit[1]) not in numbers or int(hit[1]) in recorded:
                    problem(res, rows[i] + " · 요청 번호가 없거나 겹칩니다.")
                    continue
                recorded.add(int(hit[1]))
                block = rows[i+1:j]
                marks = [x for x, s in enumerate(block) if s.startswith("### ")]
                positions = [x for x in marks if not re.search(DATE, block[x])]
                if [block[x] for x in positions] != FIELDS:
                    problem(res, rows[i] + " · RES 양식의 항목과 순서를 확인하세요.")
                for x in marks:
                    y = next((m for m in marks if m > x), len(block))
                    if not any(line.strip() and not line.startswith("#") for line in block[x+1:y]):
                        problem(res, rows[i] + " · 빈 항목 " + block[x])
        missing = sorted(set(numbers) - recorded)
        if missing:
            info.append(path.name + " · 기록 없음 " + ", ".join(map(str, missing)))
    return len(reqs), len(results), errors, info


if __name__ == "__main__":
    count, responses, errors, info = check(ROOT)
    for note in info:
        print("안내", note)
    for error in errors:
        print("확인", error)
    print("REQ {}개 · RES {}개 · 형식 확인 필요 {}건".format(count, responses, len(errors)))
    raise SystemExit(1 if errors else 0)
