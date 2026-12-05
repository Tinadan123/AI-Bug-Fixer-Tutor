"""Checks Python code: syntax errors (using ast) and common mistakes."""

import ast
import builtins
import re

from services.issue_builder import _issue

# Function-name words used to guess what a function should do.
ADDITION_NAMES = ("add", "sum", "plus", "addition")
SUBTRACTION_NAMES = ("subtract", "minus", "difference")


def scan_python(code, lines):
    issues = []

    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        line_number = exc.lineno or 1

        source_line = (
            lines[line_number - 1]
            if 1 <= line_number <= len(lines)
            else ""
        )

        issues.append(_issue(
            "error",
            "Python syntax error",
            line_number,
            exc.msg,
            "Check indentation, brackets, quotes, colons and the indicated line.",
            source_line
        ))

        return issues, False

    # Detect possible arithmetic operator mismatch
    addition_names = ADDITION_NAMES
    subtraction_names = SUBTRACTION_NAMES

    for function_node in ast.walk(tree):
        if not isinstance(
            function_node, (ast.FunctionDef, ast.AsyncFunctionDef)
        ):
            continue

        function_name = function_node.name.lower()

        name_suggests_addition = any(
            word in function_name for word in addition_names
        )

        name_suggests_subtraction = any(
            word in function_name for word in subtraction_names
        )

        for child in ast.walk(function_node):
            if not isinstance(child, ast.Return):
                continue

            value = child.value

            if not isinstance(value, ast.BinOp):
                continue

            possible_mismatch = (
                name_suggests_addition and isinstance(value.op, ast.Sub)
            ) or (
                name_suggests_subtraction and isinstance(value.op, ast.Add)
            )

            if possible_mismatch:
                line_number = value.lineno

                source_line = (
                    lines[line_number - 1]
                    if 1 <= line_number <= len(lines)
                    else ""
                )

                expected_operator = (
                    "+" if name_suggests_addition else "-"
                )

                issues.append(_issue(
                    "warning",
                    "Possible logical operator mismatch",
                    line_number,
                    f"Function '{function_node.name}' may have an arithmetic "
                    "mismatch: its name and return operator appear inconsistent.",
                    f"Review whether '{expected_operator}' is intended. "
                    "Check the requirements or tests before changing the code.",
                    source_line
                ))

    # Collect every name the code defines: variables, arguments, imports,
    # functions, classes and "except ... as name".
    known_names = set()

    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
            known_names.add(node.id)

        elif isinstance(node, ast.arg):
            known_names.add(node.arg)

        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                known_names.add(alias.asname or alias.name.split(".")[0])

        elif isinstance(node, ast.ExceptHandler) and node.name:
            known_names.add(node.name)

        elif isinstance(
            node,
            (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
        ):
            known_names.add(node.name)

    builtin_names = set(dir(builtins))

    # Conservative check for possible undefined function calls
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            name = node.func.id

            if (
                name not in known_names
                and name not in builtin_names
                and name not in {"self", "cls"}
            ):
                if name[:1].islower() and not name.startswith("__"):
                    line_number = node.lineno

                    source_line = (
                        lines[line_number - 1]
                        if line_number <= len(lines)
                        else ""
                    )

                    issues.append(_issue(
                        "warning",
                        "Possible undefined function or name",
                        line_number,
                        f"'{name}' is called, but a simple scan could not find a matching definition or builtin.",
                        "Check spelling, imports, and whether the function is defined in another module.",
                        source_line
                    ))

    for number, line in enumerate(lines, 1):
        stripped = line.strip()

        if re.search(r"\bexcept\s*:", stripped):
            issues.append(_issue(
                "warning",
                "Bare except clause",
                number,
                "A bare except catches almost every exception and can hide failures.",
                "Catch the specific exception types you expect.",
                line
            ))

        if re.search(r"\b(?:eval|exec)\s*\(", stripped):
            issues.append(_issue(
                "warning",
                "Dynamic code execution",
                number,
                "eval/exec can execute arbitrary code and may be unsafe.",
                "Avoid it where possible and validate input carefully.",
                line
            ))

        if (
            re.search(r"\bprint\s*\(", stripped)
            and "TODO" in stripped
        ):
            issues.append(_issue(
                "info",
                "TODO near print statement",
                number,
                "This line may contain unfinished debug code.",
                "Confirm whether the print/TODO should remain.",
                line
            ))

        if re.search(
            r"\b(?:password|api_key|secret)\s*=\s*['\"][^'\"]+['\"]",
            stripped,
            re.I
        ):
            issues.append(_issue(
                "error",
                "Possible hard-coded secret",
                number,
                "A password or secret-like value appears in source code.",
                "Use environment variables and rotate any real exposed credential.",
                line
            ))

    return issues, True
