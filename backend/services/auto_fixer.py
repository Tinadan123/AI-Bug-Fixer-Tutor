"""Safe, pattern-based automatic fixes (no AI).

Only a few simple mistakes are fixed:
  1. Smart quotes  ->  normal quotes
  2. Missing colon at the end of def / if / for / while ... (only when the
     code has a syntax error)
  3. Add/subtract operator that does not match the function name
"""

import ast
import re

from services.python_scanner import ADDITION_NAMES, SUBTRACTION_NAMES

SMART_QUOTES = {
    "‘": "'",
    "’": "'",
    "“": '"',
    "”": '"',
}

COLON_PATTERN = re.compile(
    r"^(\s*)(def\s+\w+\s*\(.*\)(?:\s*->\s*.+)?|"
    r"class\s+\w+.*|"
    r"if\s+.+|elif\s+.+|else|"
    r"for\s+.+|while\s+.+|"
    r"try|except(?:\s+.*)?|finally|"
    r"with\s+.+|"
    r"async\s+def\s+.+|"
    r"async\s+for\s+.+|"
    r"async\s+with\s+.+)"
    r"\s*$"
)


def _is_valid_python(code):
    try:
        ast.parse(code)
        return True
    except (SyntaxError, ValueError):
        return False


def _fix_smart_quotes(code):
    for old, new in SMART_QUOTES.items():
        code = code.replace(old, new)

    return code


def _fix_missing_colons(code, changes):
    fixed_lines = []
    added = 0

    for line in code.splitlines():
        stripped = line.strip()

        if (
            stripped
            and not stripped.startswith("#")
            and not stripped.endswith(":")
            and COLON_PATTERN.match(line)
        ):
            line = line.rstrip() + ":"
            added += 1

        fixed_lines.append(line)

    if added:
        changes.append(
            f"Added a missing colon to {added} Python block statement(s)."
        )

    fixed = "\n".join(fixed_lines)

    if code.endswith("\n"):
        fixed += "\n"

    return fixed


def _fix_operator_mismatch(code, changes):
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError):
        return code

    lines = code.splitlines(keepends=True)
    edits = []

    for function_node in ast.walk(tree):
        if not isinstance(function_node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue

        function_name = function_node.name.lower()
        suggests_addition = any(w in function_name for w in ADDITION_NAMES)
        suggests_subtraction = any(w in function_name for w in SUBTRACTION_NAMES)

        for child in ast.walk(function_node):
            if not isinstance(child, ast.Return):
                continue

            value = child.value

            if not isinstance(value, ast.BinOp):
                continue

            mismatch = (
                suggests_addition and isinstance(value.op, ast.Sub)
            ) or (
                suggests_subtraction and isinstance(value.op, ast.Add)
            )

            if not mismatch:
                continue

            # Only fix simple, same-line expressions.
            if (
                value.left.end_lineno != value.right.lineno
                or value.left.end_lineno != value.lineno
            ):
                continue

            line_index = value.lineno - 1

            if not (0 <= line_index < len(lines)):
                continue

            line_bytes = lines[line_index].encode("utf-8")
            start = value.left.end_col_offset
            end = value.right.col_offset
            operator_area = line_bytes[start:end]

            old_operator = b"-" if suggests_addition else b"+"
            new_operator = b"+" if suggests_addition else b"-"

            position = operator_area.find(old_operator)

            if position == -1:
                continue

            edits.append((line_index, start + position, old_operator, new_operator))

    # Apply edits from bottom to top so positions stay valid.
    for line_index, position, old_op, new_op in sorted(edits, reverse=True):
        line_bytes = lines[line_index].encode("utf-8")
        line_bytes = line_bytes[:position] + new_op + line_bytes[position + len(old_op):]
        lines[line_index] = line_bytes.decode("utf-8")

    if edits:
        changes.append(
            "Corrected a possible arithmetic operator mismatch. "
            "Please verify the intended logic."
        )
        return "".join(lines)

    return code


def generate_safe_fixes(code, language):
    """Return (fixed_code, list_of_changes_made)."""
    fixed = code
    changes = []
    lang = (language or "").strip().lower()

    if lang in ("python", "py"):
        # 1. Smart quotes
        if any(q in fixed for q in SMART_QUOTES):
            fixed = _fix_smart_quotes(fixed)
            changes.append("Replaced smart quotes with standard quotes.")

        # 2. Missing colons (only if the code still has a syntax error)
        if not _is_valid_python(fixed):
            fixed = _fix_missing_colons(fixed, changes)

        # 3. Operator mismatch (needs code that parses)
        fixed = _fix_operator_mismatch(fixed, changes)

    if not changes:
        changes.append("No automatic fix found. Manual correction is needed.")

    return fixed, changes
