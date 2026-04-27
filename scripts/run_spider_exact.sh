#!/usr/bin/env bash
# run_spider_exact.sh - Runs Spider benchmark for Exact Match metric only
# Usage: ./run_spider_exact.sh <predictions_file>

set -e

# Activate virtual environment
source $(pwd)/venv/bin/activate

if [ -z "$1" ]; then
  echo "Usage: $0 <predictions_file>"
  exit 1
fi

PREDICTIONS="$1"

# Invoke the existing evaluation script with 'match' mode
python -m norpcopilot.evaluation.evaluate \
  --predictions $PREDICTIONS \
  --metric match
