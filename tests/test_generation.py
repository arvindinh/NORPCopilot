import pytest
import networkx as nx
from norpcopilot.graph.network import schema_to_graph
from norpcopilot.cli.generate import get_table_schema

def test_related_tables_extraction():
    schemas = {
        "testdb": [
            {
                "name": "users",
                "columns": [{"name": "id", "type": "int", "primary_key": True}]
            },
            {
                "name": "posts",
                "columns": [
                    {"name": "id", "type": "int", "primary_key": True},
                    {"name": "user_id", "type": "int", "foreign_key": {"table": "users", "column": "id"}}
                ]
            }
        ]
    }
    
    G = schema_to_graph(schemas)
    UG = G.to_undirected()
    
    retrieved_node = ("table", "testdb", "posts")
    neighbors = list(UG.neighbors(retrieved_node))
    
    related_tables = set()
    for n in neighbors:
        if n[0] == "table":
            related_tables.add((n[1], n[2]))
            
    assert ("testdb", "users") in related_tables

def test_get_table_schema():
    schemas = {
        "testdb": [{"name": "users", "columns": []}]
    }
    assert get_table_schema(schemas, "testdb", "users") is not None
    assert get_table_schema(schemas, "testdb", "nonexistent") is None
