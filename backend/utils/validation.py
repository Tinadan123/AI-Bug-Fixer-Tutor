"""Checks the data sent by the frontend, so route files stay short."""

from flask import jsonify, request

import config


def get_payload():
    """Return the JSON body as a dict (empty dict if invalid)."""
    return request.get_json(silent=True) or {}


def error(message, status=400, **extra):
    """Return a JSON error response."""
    return jsonify({"error": message, **extra}), status


def check_code(code, max_chars=config.MAX_CODE_CHARS, what="analyze"):
    """Return an error response if `code` is not usable, otherwise None."""
    if not isinstance(code, str) or not code.strip():
        return error(f"Please provide code to {what}.")

    if len(code) > max_chars:
        return error(
            f"Code is over {max_chars // 1_000_000} MB. Split it into smaller pieces.",
            413,
        )

    return None


def check_text(value, label):
    """Return an error response if `value` is not a string, otherwise None."""
    if not isinstance(value, str):
        return error(f"Invalid {label}.")

    return None
