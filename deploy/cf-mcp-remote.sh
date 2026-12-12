#!/usr/bin/env bash
# Runs cf-mcp-remote.py under bws run (dev-vps-runtime), the way cf-site.sh runs cf-site.py.
#   deploy/cf-mcp-remote.sh          dry run
#   deploy/cf-mcp-remote.sh apply    create or fix the Access app and policy
set -euo pipefail
set +x
HERE="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
set -a
# shellcheck disable=SC1090
. "$HOME/.secrets/bws.env"
set +a
exec bws run --project-id 9b09cc48-0a19-426c-b1fb-b4a2007f028a -- python3 "$HERE/cf-mcp-remote.py" "$@"
