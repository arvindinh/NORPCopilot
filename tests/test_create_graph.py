import json

from norpcopilot.graph.network import schema_to_graph


def test_nodes_exist():
    with open("tests/data/simple_schema.json") as f:
        schema = json.load(f)

    G = schema_to_graph(schema)

    assert ("db", "testdb") in G.nodes
    assert ("table", "testdb", "users") in G.nodes
    assert ("table", "testdb", "posts") in G.nodes

def test_foreign_key_edge():
    with open("tests/data/simple_schema.json") as f:
        schema = json.load(f)

    G = schema_to_graph(schema)

    posts = ("table", "testdb", "posts")
    users = ("table", "testdb", "users")

    assert G.has_edge(posts, users)

def test_database_table_edges():
    with open("tests/data/simple_schema.json") as f:
        schema = json.load(f)

    G = schema_to_graph(schema)

    db = ("db", "testdb")
    users = ("table", "testdb", "users")

    assert G.has_edge(db, users)

import networkx as nx

def test_join_path():
    with open("tests/data/simple_schema.json") as f:
        schema = json.load(f)

    G = schema_to_graph(schema)

    posts = ("table", "testdb", "posts")
    users = ("table", "testdb", "users")

    path = nx.shortest_path(G, posts, users)

    assert path == [posts, users]