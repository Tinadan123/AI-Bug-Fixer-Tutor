"""Builds one issue (problem) record in the same format everywhere."""


def _issue(
    severity,
    title,
    line,
    message,
    suggestion="",
    code="",
    end_line=None
):
    item = {
        "severity": severity,
        "title": title,
        "line": int(line or 1),
        "message": message,
        "suggestion": suggestion
    }

    if code:
        item["code"] = code[:500]

    if end_line and end_line != line:
        item["end_line"] = int(end_line)

    return item
