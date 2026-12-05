"""POST /analyze  -> find bugs.   POST /fix  -> safe automatic fix (no AI)."""

from flask import Blueprint, jsonify

from services.auto_fixer import generate_safe_fixes
from services.bug_scanner import analyze_code
from utils.validation import check_code, check_text, get_payload

analyze_bp = Blueprint("analyze", __name__)


@analyze_bp.post("/analyze")
def analyze():
    payload = get_payload()
    code = payload.get("code", "")
    language = payload.get("language", "unknown")

    problem = check_code(code, what="analyze") or check_text(language, "language")
    if problem:
        return problem

    return jsonify(analyze_code(code, language))


@analyze_bp.post("/fix")
def fix():
    payload = get_payload()
    code = payload.get("code", "")
    language = payload.get("language", "unknown")

    problem = check_code(code, what="fix") or check_text(language, "language")
    if problem:
        return problem

    fixed_code, applied_fixes = generate_safe_fixes(code, language)
    report = analyze_code(fixed_code, language)

    explanation = (
        "This version applies only a small set of safe, "
        "pattern-based fixes. It does not rewrite every logic bug. "
        "Compare the result with your original code, run tests, "
        "and keep a backup.\n\n"
        + report.get("explanation", "")
    )

    return jsonify({
        "fixed_code": fixed_code,
        "applied_fixes": applied_fixes,
        "report": report,
        "explanation": explanation,
    })
