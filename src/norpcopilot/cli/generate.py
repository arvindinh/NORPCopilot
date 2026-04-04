import argparse
import json
import networkx as nx

from norpcopilot.retrieval.embedding import SentenceTransformerEmbedder
from norpcopilot.retrieval.index import SchemaRetriever
from norpcopilot.graph.network import schema_to_graph
from norpcopilot.generation.sql import generate_sql

def load_schemas(filepath: str) -> dict:
    with open(filepath, 'r') as f:
        return json.load(f)

def create_schema_summary(schema: dict, db_name: str) -> str:
    table_name = schema.get("name", "Unknown")
    columns = []
    for col in schema.get("columns", []):
        col_desc = f"{col['name']} ({col['type']})"
        if col.get("primary_key"):
            col_desc += " PK"
        columns.append(col_desc)
    cols_str = ", ".join(columns)
    return f"Table: {table_name}. Database: {db_name}. Columns: {cols_str}."

def get_table_schema(schemas: dict, database: str, table_name: str) -> dict:
    for table in schemas.get(database, []):
        if table["name"] == table_name:
            return table
    return None

def main():
    parser = argparse.ArgumentParser(description="Generate SQL using NL2SQL.")
    parser.add_argument("--schema_file", type=str, default="data/processed/schemas.json", help="Path to schemas.json")
    parser.add_argument("--query", type=str, required=True, help="Natural language query")
    parser.add_argument("--top_k", type=int, default=3, help="Number of schemas to retrieve")
    args = parser.parse_args()

    schemas = load_schemas(args.schema_file)
    
    # 1. Build Graph
    G = schema_to_graph(schemas)
    UG = G.to_undirected()

    # 2. Build index
    docs = []
    metadatas = []
    for db_name, tables in schemas.items():
        for schema in tables:
            docs.append(create_schema_summary(schema, db_name))
            metadatas.append({
                "table_name": schema.get("name"),
                "database": db_name
            })
            
    embedder = SentenceTransformerEmbedder()
    retriever = SchemaRetriever(embedder=embedder)
    retriever.add_schemas(docs, metadatas)
    
    # 3. Retrieve
    results = retriever.search(args.query, top_k=args.top_k)
    
    # 4. Gather schemas for retrieved + related tables
    relevant_tables = set() # store tuples of (database, table_name)
    for res in results:
        node = ("table", res["database"], res["table_name"])
        relevant_tables.add((res["database"], res["table_name"]))
        
        # get 1-hop neighbors
        if UG.has_node(node):
            for neighbor in UG.neighbors(node):
                if neighbor[0] == "table":
                    relevant_tables.add((neighbor[1], neighbor[2]))
                    
    # collect actual schemas structured as JSON
    context_schemas = []
    for db, t_name in relevant_tables:
        s = get_table_schema(schemas, db, t_name)
        if s:
            context_schemas.append({"database": db, "schema": s})
            
    context_schema_str = json.dumps(context_schemas, indent=2)
    
    print(f"\nNatural Language Query: '{args.query}'\n")
    print(f"Retrieved Context Size: {len(context_schemas)} tables.")
    
    # 5. Generate SQL
    sql_result = generate_sql(args.query, context_schema_str)
    
    print("-" * 50)
    print(f"Description:\n{sql_result.description}\n")
    print("Generated SQL:\n```sql")
    print(f"{sql_result.sql_code}")
    print("```\n")

if __name__ == "__main__":
    main()
