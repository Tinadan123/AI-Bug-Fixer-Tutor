#!/usr/bin/env bash
# Run this ONE time. It creates a virtual environment and installs packages.
cd "$(dirname "$0")/../backend" || exit 1
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
[ -f .env ] || cp .env.example .env
echo "Done! Now open backend/.env and paste your GROQ_API_KEY."
