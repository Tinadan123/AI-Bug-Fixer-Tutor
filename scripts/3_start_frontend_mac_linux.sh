#!/usr/bin/env bash
cd "$(dirname "$0")/../frontend" || exit 1
echo "Open http://127.0.0.1:5500"
python3 -m http.server 5500 --bind 127.0.0.1
