#!/usr/bin/env bash
# Sends what Prometheus Alertmanager sends when an alert fires.
set -euo pipefail
name="${1:-NodeDiskUsageHigh}" instance="${2:-db-1}"
curl -sS localhost:8765/alerts -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $(cat "$(dirname "$0")/alerts.token")" -d @- <<JSON
{"version": "4", "status": "firing", "alerts": [{"status": "firing", "labels": {"alertname": "$name", "instance": "$instance"}}]}
JSON
echo
