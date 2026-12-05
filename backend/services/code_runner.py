"""Runs Python code in a separate process with a time limit.

WARNING: this executes the user's code on your computer. It is disabled
by default (see ENABLE_CODE_RUNNER in config.py / .env).
"""

import os
import subprocess
import sys
import tempfile

import config


def run_python(code):
    """Run code and return a dict: success, output, error, return_code."""
    with tempfile.TemporaryDirectory() as temp_dir:
        file_path = os.path.join(temp_dir, "user_code.py")

        with open(file_path, "w", encoding="utf-8") as file:
            file.write(code)

        safe_env = {
            "PATH": os.environ.get("PATH", ""),
            "SYSTEMROOT": os.environ.get("SYSTEMROOT", ""),
            "WINDIR": os.environ.get("WINDIR", ""),
            "TEMP": temp_dir,
            "TMP": temp_dir,
            "PYTHONIOENCODING": "utf-8",
        }

        result = subprocess.run(
            [sys.executable, "-I", file_path],
            cwd=temp_dir,
            capture_output=True,
            text=True,
            timeout=config.RUN_TIMEOUT_SECONDS,
            env=safe_env,
        )

        return {
            "success": result.returncode == 0,
            "output": result.stdout[-10000:],
            "error": result.stderr[-10000:],
            "return_code": result.returncode,
        }
