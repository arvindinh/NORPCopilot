import argparse
import json
from norpcopilot.retrieval.embedding import SentenceTransformerEmbedder
from norpcopilot.retrieval.index import SchemaRetriever

def load_schemas(filepath: str) -> list[dict]:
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

def main():
    parser = argparse.ArgumentParser(description="Route schema queries using vector embeddings.")
    parser.add_argument("--schema_file", type=str, default="data/schemas.json", help="Path to schemas.json")
    parser.add_argument("--query", type=str, required=True, help="Natural language query to route")
    parser.add_argument("--top_k", type=int, default=3, help="Number of schemas to retrieve")
    args = parser.parse_args()

    schemas = load_schemas(args.schema_file)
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
    
    print(f"\nQuery: '{args.query}'\n")
    results = retriever.search(args.query, top_k=args.top_k)
    
    print("Top retrieved schemas:")
    for i, res in enumerate(results):
        print(f"{i+1}. Table: {res['table_name']} (DB: {res['database']}) - Distance: {res['distance']:.4f}")

if __name__ == "__main__":
    main()
