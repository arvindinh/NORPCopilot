import json
import argparse
import re
from pathlib import Path
from sqlglot import parse, exp

FK_ALTER_RE = re.compile(
    r"""
    alter\s+table\s+`?(?P<table>\w+)`?\s+
    add\s+constraint\s+`?(?P<constraint>\w+)`?\s+
    foreign\s+key\s*\(\s*`?(?P<col>\w+)`?\s*\)\s+
    references\s+`?(?P<ref_table>\w+)`?\s*\(\s*`?(?P<ref_col>\w+)`?\s*\)
    """,
    re.IGNORECASE | re.VERBOSE | re.DOTALL,
)

def _find_column(table_info: dict, col_name: str) -> dict | None:
    col_name = col_name.lower()
    for c in table_info["columns"]:
        if c["name"] == col_name:
            return c
    return None

def _ensure_table(db_schema_list: list, table_lookup: dict, table_name: str) -> dict:
    table_name = table_name.lower()
    if table_name in table_lookup:
        return table_lookup[table_name]

    table_info = {
        "name": table_name,
        "normalized_name": table_name,
        "columns": [],
    }
    table_lookup[table_name] = table_info
    db_schema_list.append(table_info)
    return table_info


def extract_sql_schema(sql_file_path: str, db_name: str, dialect: str = "mysql") -> dict:
    with open(sql_file_path, "r", encoding="utf-8") as f:
        sql_content = f.read()

    statements = parse(sql_content, read=dialect)

    db_schema = {db_name: []}
    table_lookup = {}

    # Build tables + columns from CREATE TABLE
    for stmt in statements:
        if not isinstance(stmt, exp.Create):
            continue

        schema = stmt.this
        if not isinstance(schema, exp.Schema):
            continue

        table_name = schema.this.name.lower()
        table_info = _ensure_table(db_schema[db_name], table_lookup, table_name)

        for node in schema.expressions:
            if isinstance(node, exp.ColumnDef):
                col_name = node.name.lower()
                col_type = node.kind.sql(dialect=dialect).lower() if node.kind else "text"

                col_info = {
                    "name": col_name,
                    "normalized_name": col_name,
                    "type": col_type,
                }

                for c in node.args.get("constraints", []) or []:
                    kind = c.kind
                    if isinstance(kind, exp.PrimaryKeyColumnConstraint):
                        col_info["primary_key"] = True
                    elif isinstance(kind, exp.Reference):
                        ref_table = kind.this.name.lower()
                        ref_col = kind.expressions[0].name.lower() if kind.expressions else None
                        if ref_col:
                            col_info["foreign_key"] = {"table": ref_table, "column": ref_col}

                table_info["columns"].append(col_info)

            elif isinstance(node, exp.PrimaryKey):
                # for PRIMARY KEY (id) inside CREATE TABLE
                for pk in node.expressions or []:
                    pk_name = pk.name.lower()
                    existing = _find_column(table_info, pk_name)
                    if existing:
                        existing["primary_key"] = True

    # Add foreign keys declared via ALTER TABLE ... FOREIGN KEY ... REFERENCES ...
    for m in FK_ALTER_RE.finditer(sql_content):
        table = m.group("table").lower()
        col = m.group("col").lower()
        ref_table = m.group("ref_table").lower()
        ref_col = m.group("ref_col").lower()

        table_info = _ensure_table(db_schema[db_name], table_lookup, table)

        existing_col = _find_column(table_info, col)
        if existing_col is None:
            existing_col = {
                "name": col,
                "normalized_name": col,
                "type": "unknown",
            }
            table_info["columns"].append(existing_col)

        existing_col["foreign_key"] = {"table": ref_table, "column": ref_col}

    return db_schema


def main():
    parser = argparse.ArgumentParser(description="Extract tables/columns/PK/FK from a .sql schema file")
    parser.add_argument("sql_file", help="Path to the .sql file")
    parser.add_argument("--db-name", required=True, help="Top-level key in the output JSON")
    parser.add_argument("--output", default="data/processed/schemas.json", help="Where to write the JSON")
    parser.add_argument("--dialect", default="mysql", help="sqlglot dialect (default: mysql)")
    args = parser.parse_args()

    if not Path(args.sql_file).exists():
        raise SystemExit(f"SQL file not found: {args.sql_file}")

    schema = extract_sql_schema(args.sql_file, args.db_name, dialect=args.dialect)

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(schema, f, indent=2)

    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()