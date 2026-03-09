import networkx as nx
from scripts.create_graph import schema_to_graph
from scripts.serialize_schema import serialize_schema

def test_serialize_schema_basic():
    schema = {
        "testdb": [
            {"name": "users", "columns": []},
            {"name": "posts", "columns": []}
        ]
    }
    
    G = schema_to_graph(schema)
    
    # We turn off shuffle to have deterministic traversal: db -> posts -> users
    # networkx successors order might vary, but for this simple graph
    # both tables are children of db. With stack.pop(), the order is reversed
    # so we expect either `testdb users posts` or `testdb posts users`.
    
    result = serialize_schema("testdb", schema["testdb"], G, separator=" ", shuffle=False)
    
    parts = result.split(" ")
    assert len(parts) == 3
    assert parts[0] == "testdb"
    assert "users" in parts
    assert "posts" in parts

def test_serialize_schema_join_path():
    # Schema with a foreign key dependency
    schema = {
        "testdb": [
            {
                "name": "users",
                "columns": [{"name": "id", "primary_key": True}]
            },
            {
                "name": "posts",
                "columns": [
                    {"name": "id", "primary_key": True},
                    {"name": "user_id", "foreign_key": {"table": "users", "column": "id"}}
                ]
            }
        ]
    }
    
    G = schema_to_graph(schema)
    
    # Since posts depends on users, there is an edge posts -> users.
    # DFS from testdb will go to users or posts.
    result = serialize_schema("testdb", schema["testdb"], G, separator=" ", shuffle=True)
    parts = result.split(" ")
    
    assert len(parts) == 3
    assert parts[0] == "testdb"
    assert set(parts[1:]) == {"users", "posts"}

def test_serialize_schema_separator():
    schema = {
        "testdb": [
            {"name": "users", "columns": []}
        ]
    }
    
    G = schema_to_graph(schema)
    
    result = serialize_schema("testdb", schema["testdb"], G, separator="|", shuffle=False)
    
    assert result == "testdb|users"
