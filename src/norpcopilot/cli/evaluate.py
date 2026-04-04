import argparse
import json
import time
import asyncio
from tqdm.asyncio import tqdm
import networkx as nx

from norpcopilot.retrieval.embedding import SentenceTransformerEmbedder
from norpcopilot.retrieval.index import SchemaRetriever
from norpcopilot.graph.network import schema_to_graph
from norpcopilot.generation.sql import async_generate_sql

def load_json(filepath: str):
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

async def evaluate_sample(idx, sample, retriever, UG, schemas, args, sem):
    async with sem:
        db_id = sample["db_id"]
        question = sample["question"]
        
        if not retriever:
            return idx, "SELECT 1"
            
        try:
            # 3. Retrieve top K for this specific DB
            results = retriever.search(question, top_k=args.top_k)
            
            # 4. Gather schemas for retrieved + related tables
            relevant_tables = set()
            for res in results:
                node = ("table", res["database"], res["table_name"])
                relevant_tables.add((res["database"], res["table_name"]))
                
                # get 1-hop neighbors
                if UG.has_node(node):
                    for neighbor in UG.neighbors(node):
                        if neighbor[0] == "table":
                            relevant_tables.add((neighbor[1], neighbor[2]))
                            
            context_schemas = []
            for db, t_name in relevant_tables:
                s = get_table_schema(schemas, db, t_name)
                if s:
                    context_schemas.append({"database": db, "schema": s})
                    
            context_schema_str = json.dumps(context_schemas, indent=2)
            
            # 5. Generate SQL
            sql_result = await async_generate_sql(question, context_schema_str)
            
            # extract sql string (remove any potential codeblock markdown)
            pred_sql = sql_result.sql_code.replace('\n', ' ')
            if pred_sql.startswith("```sql"):
                pred_sql = pred_sql[6:]
            if pred_sql.endswith("```"):
                pred_sql = pred_sql[:-3]
                
            return idx, pred_sql.strip()
            
        except Exception as e:
            print(f"Error on sample {idx}: {e}")
            # Ensure alignment with gold.sql by pushing a default
            return idx, "SELECT 1"

async def async_main():
    parser = argparse.ArgumentParser(description="Evaluate NL2SQL on Spider dataset.")
    parser.add_argument("--schema_file", type=str, default="data/processed/spider_schemas.json")
    parser.add_argument("--dev_file", type=str, default="data/spider/dev.json")
    parser.add_argument("--output", type=str, default="data/processed/predictions.sql")
    parser.add_argument("--top_k", type=int, default=5, help="Number of tables to retrieve")
    parser.add_argument("--limit", type=int, default=None, help="Number of dev examples to run")
    parser.add_argument("--concurrency", type=int, default=15, help="Number of concurrent requests")
    args = parser.parse_args()

    schemas = load_json(args.schema_file)
    dev_data = load_json(args.dev_file)
    if args.limit:
        dev_data = dev_data[:args.limit]

    print("Building schema graphs...")
    # 1. Build Graph
    G = schema_to_graph(schemas)
    UG = G.to_undirected()

    print("Building specialized retrievers...")
    embedder = SentenceTransformerEmbedder()
    db_retrievers = {}
    
    # We build an index strictly scoped to each database to match Spider evaluation bounds
    for db_name, tables in schemas.items():
        retriever = SchemaRetriever(embedder=embedder)
        docs = []
        metadatas = []
        for schema in tables:
            docs.append(create_schema_summary(schema, db_name))
            metadatas.append({
                "table_name": schema.get("name"),
                "database": db_name
            })
        retriever.add_schemas(docs, metadatas)
        db_retrievers[db_name] = retriever

    print(f"Running evaluation on {len(dev_data)} queries...")
    
    sem = asyncio.Semaphore(args.concurrency)
    
    tasks = []
    for idx, sample in enumerate(dev_data):
        db_id = sample["db_id"]
        retriever = db_retrievers.get(db_id)
        task = asyncio.create_task(evaluate_sample(idx, sample, retriever, UG, schemas, args, sem))
        tasks.append(task)
        
    results = await tqdm.gather(*tasks, desc="Evaluating")
    
    # Sort results by original query index to maintain order matching
    results.sort(key=lambda x: x[0])
    
    # Write predictions to output
    with open(args.output, 'w') as f:
        for idx, pred_sql in results:
            f.write(pred_sql + '\n')
            
    print(f"Finished writing {len(results)} predictions to {args.output}")

def main():
    asyncio.run(async_main())

if __name__ == "__main__":
    main()
