"""Main scanner. Offline-first: finds common bugs without any AI.

This is a heuristic scanner, not a full compiler or AI model.
It cannot guarantee that every bug will be found or corrected.
"""

from collections import Counter

from services.generic_scanner import scan_generic
from services.issue_builder import _issue
from services.python_scanner import scan_python

CHUNK_LINES = 250
SEVERITY_ORDER = {"error": 0, "warning": 1, "info": 2}


def _count_chunks(lines, size=CHUNK_LINES):
    return (len(lines) + size - 1) // size


def analyze_code(code, language="unknown"):
    language = (language or "unknown").lower()
    lines = code.splitlines() or [""]
    issues = []

    if language in ("python", "py"):
        language = "python"
        found, syntax_valid = scan_python(code, lines)
        issues.extend(found)
    else:
        syntax_valid = None
        issues.extend(scan_generic(lines, language))

        if language in (
            "javascript", "java", "c", "cpp", "html", "css", "unknown"
        ):
            issues.append(_issue(
                "info",
                "Heuristic scan only",
                1,
                f"{language.upper()} is checked with lightweight patterns, not a full compiler or linter.",
                "For stronger results, use the appropriate compiler, linter and unit tests."
            ))

    chunk_count = _count_chunks(lines)

    # Remove duplicate findings
    seen = set()
    unique_issues = []

    for item in issues:
        key = (item["severity"], item["title"], item["line"], item["message"])

        if key not in seen:
            seen.add(key)
            unique_issues.append(item)

    unique_issues.sort(
        key=lambda item: (item["line"], SEVERITY_ORDER.get(item["severity"], 3))
    )

    counts = Counter(item["severity"] for item in unique_issues)

    summary = (
        f"Scan complete: {len(unique_issues)} potential issue(s) — "
        f"{counts.get('error', 0)} error(s), "
        f"{counts.get('warning', 0)} warning(s), "
        f"{counts.get('info', 0)} info item(s)."
    )

    explanation = (
        f"Scanned {len(lines):,} line(s) in {chunk_count} chunk(s) "
        f"of up to {CHUNK_LINES} lines. "
        "The scanner checks common patterns and, for Python, parser syntax. "
        "Warnings are suggestions, not proof of a bug. "
        "It cannot reliably detect every logical, runtime, concurrency, "
        "or cross-file problem. Run tests and a language-specific "
        "linter/compiler before trusting a fix."
    )

    return {
        "summary": summary,
        "language": language,
        "lines_scanned": len(lines),
        "chunks_processed": chunk_count,
        "mode": "static",
        "syntax_valid": syntax_valid,
        "issues": unique_issues,
        "explanation": explanation,
    }
