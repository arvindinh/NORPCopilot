#!/bin/bash
# evaluate_spider.sh
# Helper script to run Spider benchmark evaluation for Exact Match and Execution Accuracy.

# Activate virtual environment
source venv/bin/activate

if [ "$1" == "--help" ] || [ "$1" == "-h" ]; then
    echo "Usage: ./evaluate_spider.sh [predictions_file] [etype]"
    echo ""
    echo "Arguments:"
    echo "  predictions_file: Path to the generated SQL predictions (default: results/evaluations/predictions.sql)"
    echo "  etype: Evaluation type. 'match' for Exact Match, 'exec' for Execution Accuracy, or 'both' (default: both)"
    echo ""
    echo "Example:"
    echo "  ./evaluate_spider.sh results/evaluations/predictions_3_gpt4o_full.sql both"
    exit 0
fi

PRED_FILE=${1:-"results/evaluations/predictions.sql"}
ETYPE=${2:-"both"}

if [ ! -f "$PRED_FILE" ]; then
    echo "Error: Predictions file not found at '$PRED_FILE'"
    echo "Please run the prediction generation first. Example:"
    echo "  LLM_MODEL=gpt-4o python3 -m norpcopilot.cli.evaluate --top_k 3 --output $PRED_FILE"
    exit 1
fi

GOLD_FILE="data/spider/dev_gold.sql"
DB_DIR="data/spider/database"
TABLE_FILE="data/spider/tables.json"

if [ "$ETYPE" == "match" ] || [ "$ETYPE" == "both" ]; then
    echo "================================================="
    echo "Running EXACT MATCH Evaluation..."
    echo "================================================="
    python3 data/spider/evaluation.py --gold "$GOLD_FILE" --pred "$PRED_FILE" --db "$DB_DIR" --table "$TABLE_FILE" --etype match
    echo ""
fi

if [ "$ETYPE" == "exec" ] || [ "$ETYPE" == "both" ]; then
    echo "================================================="
    echo "Running EXECUTION ACCURACY Evaluation..."
    echo "================================================="
    python3 data/spider/evaluation.py --gold "$GOLD_FILE" --pred "$PRED_FILE" --db "$DB_DIR" --table "$TABLE_FILE" --etype exec
    echo ""
fi
