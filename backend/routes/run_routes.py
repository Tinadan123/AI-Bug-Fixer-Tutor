"""POST /run  -> run Python code (OFF by default, see config.py)."""

import subprocess

from flask import Blueprint, current_app, jsonify

import config
from services.code_runner import run_python
from utils.validation import get_payload

run_bp = Blueprint("run", __name__)


def _fail(message, status):
    return jsonify({"success": False, "output": "", "error": message}), status


@run_bp.post("/run")
def run_code():
    if not config.ENABLE_CODE_RUNNER:
        return _fail(
            "Code runner is disabled. Set ENABLE_CODE_RUNNER=true in backend/.env to enable it.",
            403,
        )

    payload = get_payload()
    code = payload.get("code", "")
    language = payload.get("language", "python")

    if not isinstance(code, str) or not code.strip():
        return _fail("Please provide code to run.", 400)

    if not isinstance(language, str):
        return _fail("Invalid language.", 400)

    if language.lower() not in ("python", "py"):
        return _fail("Currently, only Python code execution is supported.", 400)

    if len(code) > config.MAX_RUN_CODE_CHARS:
        return _fail("Code is too large. Maximum size is 20 KB.", 413)

    try:
        return jsonify(run_python(code))

    except subprocess.TimeoutExpired:
        return _fail(
            f"Execution timed out. Maximum time is {config.RUN_TIMEOUT_SECONDS} seconds.",
            408,
        )

    except Exception:
        current_app.logger.exception("Code execution failed")
        return _fail("Code execution failed.", 500)
