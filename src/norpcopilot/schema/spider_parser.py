import json
import argparse
from pathlib import Path

def parse_spider_tables(input_file: str) -> dict:
    with open(input_file, 'r', encoding='utf-8') as f:
        spider_data = json.load(f)

    schemas = {}
    
    for db in spider_data:
        db_id = db['db_id']
        schemas[db_id] = []
        
        table_names = db['table_names_original']
        column_names = db['column_names_original']
        column_types = db['column_types']
        primary_keys = db['primary_keys']
        foreign_keys = db['foreign_keys']
        
        # Build table lookups
        tables = []
        for i, t_name in enumerate(table_names):
            t_name_lower = t_name.lower()
            tables.append({
                "name": t_name_lower,
                "normalized_name": t_name_lower,
                "columns": []
            })
            
        # Add columns
        # column_names is [[table_idx, column_name], ...]
        # The first column is usually [-1, "*"], which we skip.
        for col_idx, (t_idx, c_name) in enumerate(column_names):
            if t_idx == -1:
                continue
                
            c_name_lower = c_name.lower()
            c_type = column_types[col_idx].lower()
            
            col_info = {
                "name": c_name_lower,
                "normalized_name": c_name_lower,
                "type": c_type
            }
            
            if col_idx in primary_keys:
                col_info["primary_key"] = True
                
            tables[t_idx]["columns"].append(col_info)
            
        # Add foreign keys
        # foreign_keys is [[col_idx, ref_col_idx], ...]
        for col_idx, ref_col_idx in foreign_keys:
            # find table and column name for col_idx
            t_idx1, c_name1 = column_names[col_idx]
            # find table and column name for ref_col_idx
            t_idx2, c_name2 = column_names[ref_col_idx]
            
            c_name1_lower = c_name1.lower()
            c_name2_lower = c_name2.lower()
            ref_table_lower = table_names[t_idx2].lower()
            
            # update col_info with foreign key
            for col_info in tables[t_idx1]["columns"]:
                if col_info["name"] == c_name1_lower:
                    col_info["foreign_key"] = {
                        "table": ref_table_lower,
                        "column": c_name2_lower
                    }
                    break
                    
        schemas[db_id] = tables
        
    return schemas

def main():
    parser = argparse.ArgumentParser(description="Convert Spider tables.json to NORPCopilot schemas.json format")
    parser.add_argument("--tables-file", default="data/spider/tables.json", help="Path to Spider tables.json")
    parser.add_argument("--output", default="data/processed/spider_schemas.json", help="Where to write the JSON")
    args = parser.parse_args()

    input_path = Path(args.tables_file)
    if not input_path.exists():
        raise SystemExit(f"Spider tables file not found: {input_path}")

    schemas = parse_spider_tables(str(input_path))

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(schemas, f, indent=2)

    print(f"Wrote {args.output}")

if __name__ == "__main__":
    main()
