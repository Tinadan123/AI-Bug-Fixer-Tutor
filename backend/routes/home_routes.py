"""GET /  -> shows that the API is running."""

from flask import Blueprint, current_app, jsonify

home_bp = Blueprint("home", __name__)


@home_bp.get("/")
def home():
    return jsonify({
        "name": "AI Bug Fixer & Tutor API",
        "status": "running",
        "features": [
            "Bug Analysis",
            "Automatic Code Fix",
            "Groq AI Explanation",
            "Groq AI Code Fix",
        ],
        "max_input_bytes": current_app.config["MAX_CONTENT_LENGTH"],
    })
