"""Read-only check of one APT project, using only Python's standard library."""
import re
from datetime import date
from pathlib import Path
from posixpath import normpath
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[3]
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
RULES = ".apt/rules"
SKILLS = [".apt/skills/" + n + "/SKILL.md" for n in ("prd-interview", "document-interview", "architecture-design")]
RES_FORM = ".apt/templates/RES-TEMPLATE.md"
REQUIRED = ["AGENTS.md", "PERSONAL-AGENT.md", "PROJECT.md", "_workspace/memory/status.md",
            *(RULES + "/" + n + ".md" for n in ("design", "coding", "skills", "workflow")),
            ".apt/templates/REQ-TEMPLATE.md", RES_FORM, *SKILLS,
            *(".apt/skills/architecture-design/references/" + n + ".md"
              for n in ("README", "run-and-deliver", "results", "state")),
            ".apt/references/README.md"]
# v1.12까지 APT가 쓰던 자리. 사람이 같은 이름으로 둔 파일일 수도 있어 오류로 보지 않고 알리기만 한다.
OLD = ["project/BRIEF.md", "project/architecture.md", *("rules/" + n + ".md" for n in ("coding", "skills", "workflow")),
       *(s[len(".apt/"):] for s in SKILLS), "tools/checks/check_project.py",
       "workflow/REQ-TEMPLATE.md", "workflow/RES-TEMPLATE.md"]
# [글](자리 "설명"). 둘째 묶음은 닫는 괄호로, 없으면 화면에서 링크가 되지 않는다
LINK = r"\]\(\s*(<[^<>\n]*>|(?:[^\s()<>]|\([^\s()]*\))+)(?:\s+\"[^\"\n]*\")?\s*(\)?)"
WEB = r"[A-Za-z][A-Za-z0-9+.-]+:|//"
STATE = re.compile(r"^\s*(?:[-+*|]\s*)?(?:\*\*)?처리\s*상태(?=[\s:：|*])[\s:：|*]*(.*)$")


# 한 줄 안의 코드에 든 <!--는 주석을 시작하지 않는다.
SPAN = r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)"
COMMENT = re.compile(SPAN + r"|<!--.*?(-->|$)")
FENCE = re.compile(r"^ {0,3}((?:(?:[-*+]|\d{1,9}[.)]) {1,4})*)(`{3,}(?!`)(?=[^`]*$)|~{3,})")  # 1. ```처럼 번호 뒤에서 여는 것까지


def visible(text, left=None):
    """주석 안의 코드 울타리와 코드 안의 주석 기호를 본문으로 해석하지 않는다. 닫지 않아 끝까지 가려졌으면 left에 그 이름을 담는다."""
    closing, comment = None, False
    item, paragraph = False, False
    for line in text.splitlines():
        if closing:
            if closing.fullmatch(line):
                closing = None
            continue
        if comment:
            _, end, line = line.partition("-->")
            if not end:
                continue
            comment = False
        else:
            fence = FENCE.match(line)
            if fence:
                # 같은 기호를 여는 쪽의 길이 이상 쓰고 뒤에는 공백과 탭만 올 수 있다.
                closing = re.compile(" {0,%d}" % (len(fence[1]) + 3) + fence[2] + fence[2][0] + r"*[ \t]*")
                item, paragraph = bool(fence[1]), False
                if item:
                    yield line  # 번호가 붙은 줄이므로 요청으로 센다
                continue
            if not paragraph and not item and re.match(r"(?: {4}| {0,3}\t)", line):
                continue  # 목록 안의 설명은 남기고 빈 줄 뒤에 들여 쓴 코드만 제외한다
        if "<!--" in line:
            pieces, start = [], 0
            for match in COMMENT.finditer(line):
                if match[1]:  # 인라인 코드
                    continue
                pieces.append(line[start:match.start()])
                start, comment = match.end(), not match[2]
            line = "".join(pieces) + line[start:]
        line = line.rstrip()
        if line and not line[0].isspace():
            item = bool(re.match(r"[-*+]\s|\d+[.)]\s", line))
        paragraph = bool(line and not line.startswith("#"))
        yield line
    if left is not None and (closing or comment):
        left.append("코드 블록" if closing else "주석")


def numbered(lines):
    return [int(m[1]) for s in lines for m in [re.match(r"^(\d+)[.)](?:\s+\S|$)", s)] if m]


def registers(line):
    """등록 표의 첫 칸에 있는 링크가 가리키는 파일. 링크는 .apt/rules/skills.md가 있는 자리에서 읽는다."""
    cell = re.sub(SPAN, "", line.split("|")[1]) if re.match(r" {0,3}\|", line) else ""
    link = re.search(r"\[[^\]]*" + LINK, cell)
    name = unquote(re.split(r"[?#]", link[1].strip("<>"))[0]) if link and link[2] else ""
    return normpath(RULES + "/" + name) if name and not re.match(WEB, name) else None


def links(text):
    """본문의 링크가 가리키는 자리. 주석, 코드(들여 쓴 것까지), 웹 주소는 뺀다."""
    text = "\n".join(re.sub(SPAN, "", line) for line in visible(text))
    found = [name for name, closed in re.findall(LINK, text) if closed or "/" in name]  # 이름의 빈칸 때문에 끊긴 경로도 짚는다
    for label, name in re.findall(r"^ {0,3}\[(?!\^)([^\]\n]+)\]:\s*(<[^<>\n]*>|\S+)", text, re.M):
        if re.search(r"\[" + re.escape(label) + r"\](?!:)", text, re.I):  # [글][이름]처럼 실제로 쓴 것만
            found.append(name)
    return [name.strip("<>") for name in dict.fromkeys(found) if not re.match(WEB, name.strip("<>"))]


def opens(root, link):
    """일반 링크와 저장소 기준 /경로를 해석한다. 범위 밖 경로는 확인을 유보한다."""
    for raw in dict.fromkeys((re.split(r"[?#]", link)[0], link.split("#")[0], link)):
        path = root / unquote(raw).lstrip("/")
        try:
            path.resolve().relative_to(root.resolve())
            if path.exists():
                return True
        except (OSError, ValueError, RuntimeError):
            return None
    return False


def check(root):
    errors, info = [], []
    def problem(path, message):
        errors.append(str(path.relative_to(root)) + " · " + message)

    for name in REQUIRED:
        if not (root / name).is_file():
            problem(root / name, "기본 파일을 찾지 못했습니다.")

    for name in ("CLAUDE.md", "GEMINI.md"):
        if not (root / name).is_file():
            info.append(name + " · 이 도구를 사용한다면 시작 파일을 확인하세요.")

    project, written = root / "PROJECT.md", ""
    if project.is_file():
        try:
            text = project.read_text(encoding="utf-8-sig")
            written = "\n".join(visible(text))
            for link in links(text):
                exists = opens(root, link)
                if exists is None:
                    info.append("PROJECT.md · 프로젝트 밖이거나 확인할 수 없는 경로입니다: " + link)
                elif not exists:
                    problem(project, "링크한 파일을 찾지 못했습니다: " + link)
        except (OSError, UnicodeError):
            problem(project, "읽을 수 없습니다.")
    def mentioned(name):
        # 경로 바로 뒤에 조사나 마침표가 붙어도(project/BRIEF.md에, project/BRIEF.md.) 적은 것으로 봅니다.
        return re.search(r"(?<![\w./-])(?:\./|/)?"+re.escape(name)+r"(?![A-Za-z0-9_/-]|\.\w)", written)

    left = [name for name in OLD if (root / name).is_file() and not mentioned(name)]
    if left:
        info.append("지난 판에서 쓰던 자리에 파일이 있습니다: " + ", ".join(left)
                    + " · 이관 여부를 확인하세요. 직접 만든 문서는 그대로 쓸 수 있습니다.")

    table = root / RULES / "skills.md"
    if table.is_file():
        try:
            listed = {registers(line) for line in visible(table.read_text(encoding="utf-8-sig"))} - {None}
        except (OSError, UnicodeError):
            listed = set()
            problem(table, "읽을 수 없습니다.")
        for name in SKILLS:
            if name not in listed:
                problem(table, name.split("/")[2] + " 스킬이 등록되지 않았습니다. 표의 링크가 ../" + name[len(".apt/"):] + "인지 확인하세요.")
        for name in sorted(listed.difference(REQUIRED)):
            if not (root / name).is_file():
                problem(table, "등록한 링크의 파일을 찾지 못했습니다: " + name)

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
            left = []
            try:
                found[key] = path, list(visible(path.read_text(encoding="utf-8-sig"), left))
            except (OSError, UnicodeError):
                problem(path, "읽을 수 없습니다.")
            if left:
                problem(path, "닫지 않은 " + left[0] + "이 있습니다. 그 뒤에 적은 내용은 점검하지 못했습니다. 닫은 뒤 다시 실행하세요. 사람이 쓴 파일이면 사람에게 알립니다.")
        return found

    try:  # RES 양식에서 채워야 하는 줄. 기록에 그대로 있으면 채우지 않은 것이다
        form = {s for s in visible((root / RES_FORM).read_text(encoding="utf-8-sig")) if re.search(r"\[[^\]]+\](?!\()", s)}
    except (OSError, UnicodeError):
        form = set()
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
            unfilled = [s for s in rows if s in form]
            if unfilled:
                problem(res, "양식의 안내가 그대로 남은 줄이 {}개 있습니다. 첫 줄은 ‘{}’입니다.".format(len(unfilled), unfilled[0].strip()))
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
                header = block[:marks[0]] if marks else block
                if not any(m[1].strip(" \t　|*") for m in map(STATE.match, header) if m):
                    problem(res, rows[i] + " · 처리 상태가 없습니다. 완료, 부분 완료, 보류, 실패 가운데 하나를 적으세요.")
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
