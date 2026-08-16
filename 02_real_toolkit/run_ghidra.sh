#!/bin/bash
# run_ghidra.sh — Stage 1: decompile a binary with Ghidra headless
# Usage: ./run_ghidra.sh /path/to/your_binary
#
# EDIT THIS PATH to wherever you unzipped Ghidra:
GHIDRA_HOME="$HOME/ghidra_11.2_PUBLIC"

BINARY="$1"
if [ -z "$BINARY" ]; then
  echo "Usage: ./run_ghidra.sh /path/to/binary"
  exit 1
fi

PROJECT_DIR="./ghidra_project"
mkdir -p "$PROJECT_DIR"

"$GHIDRA_HOME/support/analyzeHeadless" \
  "$PROJECT_DIR" MyProject \
  -import "$BINARY" \
  -postScript export_functions.py functions_export.json \
  -scriptPath ./scripts \
  -deleteProject

echo "Done. Output: functions_export.json"
