#!/usr/bin/env bash
# macOS / Linux launcher: ./start_website.sh
cd "$(dirname "$0")"
if command -v python3 >/dev/null 2>&1; then python3 main.py
elif command -v python >/dev/null 2>&1; then python main.py
else echo "Python 3.10+ is required: https://www.python.org/downloads/"; fi
