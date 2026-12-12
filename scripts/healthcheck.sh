#!/usr/bin/env bash
# healthcheck.sh - check disk space, memory and the nginx service on devops-lab.
#
# Usage:   healthcheck.sh [DISK_THRESHOLD]
#          DISK_THRESHOLD is the highest acceptable disk usage in percent (default 80).
# Output:  one line per check, on screen and appended to /var/log/taskflow/healthcheck.log
# Exit:    0 all checks passed, 1 at least one check failed, 2 invalid usage
 
set -euo pipefail
 
THRESHOLD="${1:-80}"
LOG_FILE="${LOG_FILE:-/var/log/taskflow/healthcheck.log}"
MIN_MEMORY_MB="${MIN_MEMORY_MB:-256}"
SERVICE="${SERVICE:-nginx}"


usage() {
    echo "Usage: $0 [DISK_THRESHOLD]  (a whole number from 1 to 100, default 80)" >&2
    exit 2
}
 
log() {
    # log STATUS MESSAGE: print a timestamped line and append it to the log file
    local line
    line="$(date -u +%Y-%m-%dT%H:%M:%SZ) $1 $2"
    echo "$line"
    echo "$line" >> "$LOG_FILE"
}
 
check_disk() {
    local used
    used=$(df --output=pcent / | tail -n 1 | tr -dc '0-9')
    if (( used >= THRESHOLD )); then
        log FAIL "disk: / is ${used}% used (threshold ${THRESHOLD}%)"
        return 1
    fi
    log OK "disk: / is ${used}% used (threshold ${THRESHOLD}%)"
}
 
check_memory() {
    local available
    available=$(awk '/^MemAvailable:/ {print int($2 / 1024)}' /proc/meminfo)
    if (( available < MIN_MEMORY_MB )); then
        log FAIL "memory: ${available} MB available (minimum ${MIN_MEMORY_MB} MB)"
        return 1
    fi
    log OK "memory: ${available} MB available (minimum ${MIN_MEMORY_MB} MB)"
}


check_service() {
    if systemctl is-active --quiet "$SERVICE"; then
        log OK "service: $SERVICE is active"
    else
        log FAIL "service: $SERVICE is not active"
        return 1
    fi
}


case "$THRESHOLD" in
    ''|*[!0-9]*) usage ;;
esac
THRESHOLD=$((10#$THRESHOLD))  # read as decimal, so "08" is valid
if (( THRESHOLD < 1 || THRESHOLD > 100 )); then
    usage
fi
if ! touch "$LOG_FILE" 2>/dev/null; then
    echo "Cannot write to $LOG_FILE" >&2
    exit 2
fi
 
failures=0
for check in check_disk check_memory check_service; do
    if ! "$check"; then
        failures=$((failures + 1))
    fi
done
 
if (( failures > 0 )); then
    log FAIL "summary: $failures check(s) failed"
    exit 1
fi
log OK "summary: all checks passed"
