"""Build the reading study list from vocabulary recorded alongside each test."""
from collections import defaultdict
from html import escape
import re


def test_words(path):
    paper = passage = source = anchor = ""
    in_table = False
    has_row_source = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            paper = line[2:].removesuffix(" · Reading")
        if line.startswith("## Passage "):
            passage = line[3:].split(" · ")[0]
            source = anchor = ""
        if line.startswith("### 生词"):
            match = re.search(r"#([\w-]+)", line)
            anchor = "#" + match[1] if match else ""
            source = ""
        if line.startswith("#### Q"):
            source = line.removeprefix("#### ").split(" · ")[0].strip()
        if line.startswith("**来源："):
            source = line.removeprefix("**来源：").removesuffix("**")
        if line.startswith("| 单词或短语 |"):
            in_table = True
            has_row_source = "| 来源 |" in line
            continue
        if not line.startswith("|"):
            in_table = False
        if in_table:
            cells = [cell.strip() for cell in line.strip().strip("|").split("|", 3)]
            word, meaning = cells[:2]
            if re.fullmatch(r"[: -]+", word):
                continue
            location = [passage, source]
            if has_row_source:
                location.append(cells[2])
            yield word, meaning, paper, " · ".join(filter(None, location)), path, anchor


def archived_words(path):
    text = path.read_text(encoding="utf-8")
    if "### Vocabulary ·" not in text:
        return
    match = re.search(r"Cambridge IELTS (\d+) · Test (\d+) · (Passage \d+ · Q\d+)", text)
    if not match:
        raise ValueError(f"Missing test and question source in {path}")
    section = text.split("### Vocabulary ·", 1)[1].split("\n### ", 1)[0]
    # Historical entries stay visible in their original notes. New entries are collected by default.
    section = "\n".join(line for line in section.splitlines() if "<!-- archive-only -->" not in line)
    for word, meaning in re.findall(r"^- \*\*(.+?)\*\*（(.+)）$", section, re.M):
        yield word, meaning, f"剑雅 {match[1]} · Test {match[2]}", match[3], path, ""


def render_reading_vocabulary(knowledge):
    entries = defaultdict(list)
    papers = set()
    for directory, reader in [("test-analysis/reading", test_words), ("reading/mistakes", archived_words)]:
        for path in sorted((knowledge / directory).rglob("*.md")):
            for word, meaning, paper, location, source, anchor in reader(path):
                key = " ".join(word.casefold().split())
                record = (word, meaning, paper, location, source, anchor)
                if record not in entries[key]:
                    entries[key].append(record)
                papers.add(paper)

    rows = []
    for number, (key, records) in enumerate(entries.items(), 1):
        word = records[0][0]
        meanings = dict.fromkeys(record[1] for record in records)
        sources = []
        for _, _, paper, location, path, anchor in records:
            # Raw HTML links are relative to the published reading/vocabulary/ URL.
            target = "../../" + path.relative_to(knowledge).with_suffix("").as_posix() + "/" + anchor
            label = " · ".join(filter(None, [paper, location]))
            sources.append(f'<a data-paper="{escape(paper)}" href="{escape(target)}">{escape(label)}</a>')
        options = "".join(f"<option>{status}</option>" for status in ("Learning", "Unfamiliar", "Usable", "Mastered"))
        rows.append(
            f'<tr data-word="{escape(key)}" data-status="Learning">'
            f'<td>{number}</td><td><strong>{escape(word)}</strong></td>'
            f'<td>{escape(" / ".join(meanings))}</td>'
            f'<td><select class="mastery-select" data-vocab-id="{escape(key)}">{options}</select></td>'
            f'<td>{"<br>".join(dict.fromkeys(sources))}</td></tr>'
        )
    page = knowledge / "reading/vocabulary.md"
    template = page.read_text(encoding="utf-8")
    page.write_text(template.replace("__READING_COUNT__", str(len(rows)))
                    .replace("__PAPER_COUNT__", str(len(papers)))
                    .replace("__PAPER_OPTIONS__", "\n".join(f"<option>{escape(p)}</option>" for p in sorted(papers)))
                    .replace("__READING_ROWS__", "\n".join(rows)), encoding="utf-8")
