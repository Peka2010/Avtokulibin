#!/usr/bin/env bash
# parse-gigacode-to-csv.sh — Parse GigaCode usage_record.jsonl to CSV
#
# Source: TOKEN-METRICS.md
# Output: logs/token-consumption.csv
#
# CSV format (10 columns):
# date, source, task_id, sp, role, prompt_tokens, completion_tokens, total_tokens, cached_tokens, call_count
#
# Usage: bash scripts/parse-gigacode-to-csv.sh
# Windows (PowerShell): pwsh -File scripts/parse-gigacode-to-csv.ps1

set -euo pipefail

GIGACODE_DIR="${HOME}/.gigacode"
INPUT="${GIGACODE_DIR}/usage_record.jsonl"
OUTPUT_DIR="logs"
OUTPUT="${OUTPUT_DIR}/token-consumption.csv"

if [ ! -f "$INPUT" ]; then
    echo "ERROR: $INPUT not found"
    exit 1
fi

mkdir -p "$OUTPUT_DIR"

# Write CSV header
echo "date,source,task_id,sp,role,prompt_tokens,completion_tokens,total_tokens,cached_tokens,call_count" > "$OUTPUT"

# Parse JSONL → CSV (requires jq)
jq -r '
    .sessionId as $sid |
    (.timestamp / 1000 | todate) as $date |
    .models.CodeChat as $cc |
    [
        $date, "GigaCode", $sid, "", "CodeChat",
        ($cc.inputTokens // 0), ($cc.outputTokens // 0),
        ($cc.totalTokens // 0), ($cc.cachedTokens // 0),
        ($cc.requests // 0)
    ] | @csv
' "$INPUT" >> "$OUTPUT"

echo "Parsed $(wc -l < "$INPUT") sessions → $OUTPUT"
