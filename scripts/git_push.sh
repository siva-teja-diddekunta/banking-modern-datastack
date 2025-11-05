#!/bin/bash
# Simple wrapper script for git push automation

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

python3 "$SCRIPT_DIR/git_push_automation.py" "$@"
