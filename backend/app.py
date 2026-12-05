"""Start the backend:   python app.py

API endpoints:
  GET  /           status
  POST /analyze    find bugs
  POST /fix        safe automatic fix
  POST /ai-explain Groq AI explanation (Bengali + English)
  POST /ai-fix     Groq AI code fix
  POST /run        run Python code (disabled by default)
"""

from flask import Flask, jsonify
from flask_cors import CORS

import config
from routes.ai_routes import ai_bp
from routes.analyze_routes import analyze_bp
from routes.home_routes import home_bp
from routes.run_routes import run_bp


def create_app():
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = config.MAX_REQUEST_BYTES

    CORS(app, resources={r"/*": {"origins": config.ALLOWED_ORIGINS}})

    for blueprint in (home_bp, analyze_bp, ai_bp, run_bp):
        app.register_blueprint(blueprint)

    @app.errorhandler(413)
    def too_large(_error):
        return jsonify({"error": "Request is too large. Limit is 3 MB."}), 413

    return app


app = create_app()


if __name__ == "__main__":
    print(f"AI Bug Fixer API running at http://{config.HOST}:{config.PORT}")
    app.run(host=config.HOST, port=config.PORT, debug=config.DEBUG)
