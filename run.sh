#!/bin/bash

# stop if any command fails
set -e

python3 -m venv venv

source venv/bin/activate

pip install -r requirements.txt

python3 -m norpcopilot.schema.parser data/raw/netflixdb-mysql.sql --db-name netflixdb

python3 -m norpcopilot.cli.route \
  --schema_file data/processed/schemas.json \
  --query "What are the most popular movies by total hours viewed?" \
  --top_k 3

echo -e "\n--- Running SQL Generation pipeline ---\n"
python3 -m norpcopilot.cli.generate \
  --schema_file data/processed/schemas.json \
  --query "What are the most popular movies by total hours viewed?" \
  --top_k 3