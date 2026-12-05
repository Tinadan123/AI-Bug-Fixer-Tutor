"""POST /ai-explain  and  POST /ai-fix  -> use Groq AI."""

from flask import Blueprint, current_app, jsonify

import config
from services.ai_tutor import generate_ai_explanation, generate_ai_fix
from services.bug_scanner import analyze_code
from utils.validation import check_code, check_text, error, get_payload

ai_bp = Blueprint("ai", __name__)


@ai_bp.post("/ai-explain")
def ai_explain():
    payload = get_payload()

    original_code = payload.get("original_code", "")
    fixed_code = payload.get("fixed_code", "")
    analysis = payload.get("analysis", "")
    language = payload.get("language", "python")
    fixes = payload.get("fixes", [])

    problem = (
        check_code(original_code, what="explain")
        or check_text(fixed_code, "corrected code")
        or check_text(analysis, "analysis")
        or check_text(language, "language")
    )
    if problem:
        return problem

    if not isinstance(fixes, list):
        return error("Invalid fixes list.")

    if len(fixed_code) > config.MAX_CODE_CHARS:
        return error("Code is too large. Maximum size is 2 MB.", 413)

    try:
        explanation = generate_ai_explanation(
            original_code=original_code,
            fixed_code=fixed_code,
            analysis=analysis,
            language=language,
            fixes=fixes,
        )

        return jsonify({
            "success": True,
            "explanation": explanation,
            "provider": "Groq",
            "model": config.GROQ_MODEL,
        })

    except Exception:
        current_app.logger.exception("AI explanation failed")

        return jsonify({
            "success": False,
            "error": "AI explanation failed. Check your API key, model and internet connection.",
        }), 502


@ai_bp.post("/ai-fix")
def ai_fix():
    payload = get_payload()

    code = payload.get("code", "")
    analysis = payload.get("analysis", "")
    language = payload.get("language", "python")

    problem = (
        check_code(code, what="fix")
        or check_text(analysis, "analysis")
        or check_text(language, "language")
    )
    if problem:
        return problem

    try:
        result = generate_ai_fix(
            original_code=code,
            analysis=analysis,
            language=language,
        )

        # Scan the AI-written code again so the user sees remaining issues.
        report = analyze_code(result["fixed_code"], language)

        return jsonify({
            "success": True,
            "fixed_code": result["fixed_code"],
            "explanation": result["explanation"],
            "report": report,
            "provider": "Groq",
            "model": config.GROQ_MODEL,
        })

    except Exception:
        current_app.logger.exception("AI code fix failed")

        return jsonify({
            "success": False,
            "error": "AI code fix failed. Check your API key, model and internet connection.",
        }), 502
