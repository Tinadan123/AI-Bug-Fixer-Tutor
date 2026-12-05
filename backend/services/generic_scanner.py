"""Checks non-Python code (JavaScript, Java, C, HTML, CSS ...) with simple patterns."""

import re

from services.issue_builder import _issue


def scan_generic(lines, language):
    issues = []

    for number, line in enumerate(lines, 1):
        stripped = line.strip()

        if not stripped:
            continue

        if stripped.startswith((
            "//", "#", "/*", "*", "<!--", "-->"
        )):
            continue

        if re.search(
            r"\b(?:password|api_key|secret)\s*[:=]\s*['\"][^'\"]+['\"]",
            stripped,
            re.I
        ):
            issues.append(_issue(
                "error",
                "Possible hard-coded secret",
                number,
                "A secret-like value appears directly in source code.",
                "Use environment variables or a secret manager.",
                line
            ))

        if re.search(r"\b(?:TODO|FIXME|BUG)\b", stripped):
            issues.append(_issue(
                "info",
                "Unresolved TODO/FIXME",
                number,
                "This line is marked as unfinished or needing attention.",
                "Check whether the task is still outstanding.",
                line
            ))

        if (
            re.search(r"\bconsole\.log\s*\(", stripped)
            and language in ("javascript", "unknown")
        ):
            issues.append(_issue(
                "info",
                "Console debug statement",
                number,
                "console.log may be temporary debugging output.",
                "Remove it if it is not needed in production.",
                line
            ))

        if (
            re.search(r"==\s*(?:true|false|null|undefined)\b", stripped)
            and language == "javascript"
        ):
            issues.append(_issue(
                "warning",
                "Suspicious explicit comparison",
                number,
                "This comparison may hide a type or logic mistake.",
                "Check whether strict equality or a direct condition is intended.",
                line
            ))

        if re.search(r"\bwhile\s*\(\s*true\s*\)", stripped):
            issues.append(_issue(
                "warning",
                "Potential infinite loop",
                number,
                "An unconditional loop may run forever without a reachable exit.",
                "Verify that a break or return condition can be reached.",
                line
            ))

        if (
            re.search(r"\b(?:System\.out\.print|printf|cout)\b", stripped)
            and "TODO" in stripped
        ):
            issues.append(_issue(
                "info",
                "TODO near output statement",
                number,
                "This may be unfinished debugging or placeholder code.",
                "Review before release.",
                line
            ))

    # Basic bracket check
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    quote = None
    escaped = False

    for number, line in enumerate(lines, 1):
        for char in line:
            if quote:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == quote:
                    quote = None
                continue

            if char in ('"', "'", "`"):
                quote = char
                continue

            if char in "([{":
                stack.append((char, number))

            elif char in ")]}":
                if stack and stack[-1][0] == pairs[char]:
                    stack.pop()
                else:
                    issues.append(_issue(
                        "warning",
                        "Possibly unmatched closing bracket",
                        number,
                        f"The closing bracket '{char}' does not match the scanner's current bracket stack.",
                        "Check brackets manually. Comments and language syntax may affect this check.",
                        line
                    ))
                    break

    if stack:
        char, line_number = stack[-1]

        source_line = (
            lines[line_number - 1]
            if line_number <= len(lines)
            else ""
        )

        issues.append(_issue(
            "warning",
            "Possibly unclosed bracket",
            line_number,
            f"The bracket '{char}' may not have a matching closing bracket.",
            "Check the surrounding block. This heuristic can produce false positives.",
            source_line
        ))

    return issues
