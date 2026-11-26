#!/bin/bash
# cleanup-backups.sh — Automatic backup cleanup per RULE-5
# Удаляет backup-файлы старше N дней (по умолчанию 90)
# Usage: ./cleanup-backups.sh [дней]
# Scheduler: launchd (macOS) или crontab (Linux), ежедневно в 03:00

set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
BACKUP_DIR="$PROJECT_DIR/backups"
RETENTION_DAYS=${1:-90}
LOG_FILE="/tmp/autokulibin-cleanup.log"
LOCK_FILE="/tmp/autokulibin-cleanup.lock"

# --- Safety: prevent concurrent runs ---
if [ -f "$LOCK_FILE" ]; then
  LOCK_PID=$(cat "$LOCK_FILE")
  if kill -0 "$LOCK_PID" 2>/dev/null; then
    echo "[$(date -Iseconds 2>/dev/null || date)] SKIP: Already running (PID $LOCK_PID)" >> "$LOG_FILE"
    exit 0
  fi
fi
echo $$ > "$LOCK_FILE"
trap 'rm -f "$LOCK_FILE"' EXIT

echo "============================================" >> "$LOG_FILE"
echo "[$(date -Iseconds 2>/dev/null || date)] RULE-5 Cleanup started" >> "$LOG_FILE"
echo "Project: $PROJECT_DIR" >> "$LOG_FILE"
echo "Retention: $RETENTION_DAYS days" >> "$LOG_FILE"

# --- Pre-check ---
if [ ! -d "$BACKUP_DIR" ]; then
  echo "[$(date -Iseconds 2>/dev/null || date)] SKIP: Backup dir not found" >> "$LOG_FILE"
  exit 0
fi

TOTAL_BEFORE=$(find "$BACKUP_DIR" -type f 2>/dev/null | wc -l)
SIZE_BEFORE=$(du -sh "$BACKUP_DIR" 2>/dev/null | awk '{print $1}' || echo "0")

echo "Files before: $TOTAL_BEFORE | Size: $SIZE_BEFORE" >> "$LOG_FILE"

# --- Cleanup ---
DELETED_FILES=$(find "$BACKUP_DIR" -type f -mtime +"$RETENTION_DAYS" 2>/dev/null || true)
DELETED_COUNT=0

if [ -n "$DELETED_FILES" ]; then
  echo "$DELETED_FILES" | while read -r file; do
    rm -f "$file"
    echo "  Deleted: $file" >> "$LOG_FILE"
  done
  DELETED_COUNT=$(echo "$DELETED_FILES" | wc -l)
fi

# --- Post-check ---
TOTAL_AFTER=$(find "$BACKUP_DIR" -type f 2>/dev/null | wc -l)
SIZE_AFTER=$(du -sh "$BACKUP_DIR" 2>/dev/null | awk '{print $1}' || echo "0")

echo "Files deleted: $DELETED_COUNT" >> "$LOG_FILE"
echo "Files remaining: $TOTAL_AFTER | Size: $SIZE_AFTER" >> "$LOG_FILE"
echo "[$(date -Iseconds 2>/dev/null || date)] RULE-5 Cleanup finished" >> "$LOG_FILE"
echo "============================================" >> "$LOG_FILE"
