#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
command -v gitleaks >/dev/null 2>&1 || { echo "Install Gitleaks before committing." >&2; exit 1; }
# Scan all local files, including notebooks and ignored outputs. Fully redact findings.
gitleaks dir . --config .gitleaks.toml --redact=100 --no-banner
if git rev-parse --git-dir >/dev/null 2>&1; then
    # Scan the staged snapshot, including files removed from the working tree.
    git diff --cached --binary --no-ext-diff --no-textconv | gitleaks stdin --config .gitleaks.toml --redact=100 --no-banner
fi
