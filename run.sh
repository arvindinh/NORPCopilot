#!/bin/bash

# stop if any command fails
set -e

python3 -m venv venv

source venv/bin/activate

pip install -r requirements.txt

python3 scripts/extract_schema.py data/raw/netflixdb-mysql.sql --db-name netflixdb