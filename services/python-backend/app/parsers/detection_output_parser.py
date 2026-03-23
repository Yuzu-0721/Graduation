import re
from typing import Any

SEPARATOR_LINE = "----------------------------------------------"

SECTION_TITLE_RE = re.compile(r".+检测(?:检测)?$")

META_PREFIXES = (
    "正在获取页码",
    "成功获取页码信息",
    "正在生成报告",
    "正在将报告转为PDF",
    "报告转换成功",
    "报告生成成功",
)

ISSUE_HINTS = (
    "错误",
    "不应",
    "缺少",
    "不一致",
    "未能找到路径",
    "格式不正确",
    "格式错误",
    "出错",
    "应为",
    "不能",
)


def _is_section_title(line: str) -> bool:
    return bool(SECTION_TITLE_RE.match(line.strip())) and not line.strip().startswith("正在")


def _is_issue_line(line: str) -> bool:
    text = line.strip()
    return any(hint in text for hint in ISSUE_HINTS)


def parse_detection_output(raw_stdout: str) -> dict[str, Any]:
    lines = [line.rstrip("\r") for line in raw_stdout.splitlines()]

    sections: list[dict[str, Any]] = []
    current_section: dict[str, Any] | None = None

    prelude_lines: list[str] = []
    meta_lines: list[str] = []
    unknown_section_lines: list[str] = []

    for raw in lines:
        line = raw.strip()
        if not line:
            continue

        if line == SEPARATOR_LINE:
            continue

        if line.startswith("<=") and "检测用时" in line:
            meta_lines.append(line)
            continue

        if any(line.startswith(prefix) for prefix in META_PREFIXES):
            meta_lines.append(line)
            continue

        if _is_section_title(line):
            current_section = {
                "name": line,
                "issues": [],
                "raw_lines": [],
            }
            sections.append(current_section)
            continue

        if current_section is None:
            prelude_lines.append(line)
            continue

        current_section["raw_lines"].append(line)
        if _is_issue_line(line):
            current_section["issues"].append(line)

    issue_count = 0
    section_summaries: list[dict[str, Any]] = []
    for index, section in enumerate(sections, start=1):
        count = len(section["issues"])
        issue_count += count
        section_summaries.append(
            {
                "index": index,
                "name": section["name"],
                "status": "failed" if count > 0 else "passed",
                "issue_count": count,
                "issues": section["issues"],
            }
        )

    if not sections and prelude_lines:
        unknown_section_lines = prelude_lines[:]

    return {
        "summary": {
            "section_count": len(section_summaries),
            "failed_section_count": len([s for s in section_summaries if s["status"] == "failed"]),
            "issue_count": issue_count,
            "has_issues": issue_count > 0,
        },
        "sections": section_summaries,
        "meta": {
            "prelude_lines": prelude_lines,
            "meta_lines": meta_lines,
            "unknown_lines": unknown_section_lines,
        },
    }
