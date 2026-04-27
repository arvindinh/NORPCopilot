import json
import time
import asyncio
import tiktoken
import networkx as nx
import os
from dotenv import load_dotenv

from norpcopilot.retrieval.embedding import SentenceTransformerEmbedder
from norpcopilot.retrieval.index import SchemaRetriever
from norpcopilot.graph.network import schema_to_graph
from norpcopilot.generation.sql import async_generate_sql
from norpcopilot.cli.evaluate import create_schema_summary, get_table_schema

load_dotenv()

def load_json(filepath: str):
    with open(filepath, 'r') as f:
        return json.load(f)

async def main():
    schemas = load_json("data/processed/spider_schemas.json")
    dev_data = load_json("data/spider/dev.json")
    
    print("Building schema graphs...")
    G = schema_to_graph(schemas)
    UG = G.to_undirected()

    print("Building retrievers...")
    embedder = SentenceTransformerEmbedder()
    db_retrievers = {}
    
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

    enc = tiktoken.encoding_for_model("gpt-4o")
    
    total_full_tokens = 0
    total_rag_tokens = 0
    
    print("Computing tokens for all 1034 queries...")
    for sample in dev_data:
        db_id = sample["db_id"]
        question = sample["question"]
        
        # FULL SCHEMA
        full_schema_tables = schemas.get(db_id, [])
        full_schema_str = json.dumps(full_schema_tables, indent=2)
        total_full_tokens += len(enc.encode(full_schema_str))
        
        # RAG SCHEMA
        retriever = db_retrievers.get(db_id)
        if retriever:
            results = retriever.search(question, top_k=3)
            relevant_tables = set()
            for res in results:
                node = ("table", res["database"], res["table_name"])
                relevant_tables.add((res["database"], res["table_name"]))
                if UG.has_node(node):
                    for neighbor in UG.neighbors(node):
                        if neighbor[0] == "table":
                            relevant_tables.add((neighbor[1], neighbor[2]))
                            
            context_schemas = []
            for db, t_name in relevant_tables:
                s = get_table_schema(schemas, db, t_name)
                if s:
                    context_schemas.append({"database": db, "schema": s})
            
            rag_schema_str = json.dumps(context_schemas, indent=2)
            total_rag_tokens += len(enc.encode(rag_schema_str))

    avg_full = total_full_tokens / len(dev_data)
    avg_rag = total_rag_tokens / len(dev_data)
    
    print("\n--- 1. Context Reduction Metrics ---")
    print(f"Total Queries: {len(dev_data)}")
    print(f"Average Full Schema Tokens: {avg_full:.2f}")
    print(f"Average RAG Schema Tokens: {avg_rag:.2f}")
    reduction = ((avg_full - avg_rag) / avg_full) * 100
    print(f"Context Reduction: {reduction:.2f}%")
    
    print("\n--- 2. Cost Savings Estimation (gpt-4o @ $2.50 / 1M input tokens) ---")
    full_cost = (total_full_tokens / 1_000_000) * 2.50
    rag_cost = (total_rag_tokens / 1_000_000) * 2.50
    print(f"Estimated Cost for 1034 queries (Full Schema): ${full_cost:.4f}")
    print(f"Estimated Cost for 1034 queries (RAG Schema): ${rag_cost:.4f}")
    
    print("\n--- 3. Latency Benchmarking (Running 10 queries via API) ---")
    # Sample 10 queries for latency
    sample_data = dev_data[:10]
    
    full_latency = []
    rag_latency = []
    
    for sample in sample_data:
        question = sample["question"]
        db_id = sample["db_id"]
        
        # FULL
        full_schema_tables = schemas.get(db_id, [])
        full_schema_str = json.dumps(full_schema_tables, indent=2)
        start = time.time()
        await async_generate_sql(question, full_schema_str)
        full_latency.append(time.time() - start)
        
        # RAG
        retriever = db_retrievers.get(db_id)
        results = retriever.search(question, top_k=3)
        relevant_tables = set()
        for res in results:
            node = ("table", res["database"], res["table_name"])
            relevant_tables.add((res["database"], res["table_name"]))
            if UG.has_node(node):
                for neighbor in UG.neighbors(node):
                    if neighbor[0] == "table":
                        relevant_tables.add((neighbor[1], neighbor[2]))
                        
        context_schemas = []
        for db, t_name in relevant_tables:
            s = get_table_schema(schemas, db, t_name)
            if s:
                context_schemas.append({"database": db, "schema": s})
        rag_schema_str = json.dumps(context_schemas, indent=2)
        
        start = time.time()
        await async_generate_sql(question, rag_schema_str)
        rag_latency.append(time.time() - start)

    avg_full_lat = sum(full_latency) / len(full_latency)
    avg_rag_lat = sum(rag_latency) / len(rag_latency)
    
    print(f"Average Latency (Full Schema): {avg_full_lat:.2f} seconds")
    print(f"Average Latency (RAG Schema): {avg_rag_lat:.2f} seconds")
    lat_reduction = ((avg_full_lat - avg_rag_lat) / avg_full_lat) * 100
    print(f"Latency Reduction: {lat_reduction:.2f}%")

if __name__ == "__main__":
    asyncio.run(main())
