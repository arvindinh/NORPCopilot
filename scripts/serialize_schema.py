import random
import networkx as nx

def serialize_schema(
    db_name: str, tables: list, G: nx.DiGraph, separator: str, shuffle: bool = True
) -> str:
    """
    Serialize a schema into a depth-first-search pre-order sequence of graph G.
    """
    # Check separator is not in labels
    assert separator not in db_name
    assert all(separator not in t["name"] for t in tables)

    # In create_graph.py, the DB node is ("db", db_name) and table nodes are ("table", db_name, table_name)
    db_node = ("db", db_name)
    nodes = {db_node} | {("table", db_name, t["name"]) for t in tables}
    
    stack = [db_node]
    visited = []
    
    while stack:
        node = stack.pop()
        
        if node not in visited:
            visited.append(node)
            
        if set(visited) == nodes:
            break

        # Get children that are part of our relevant `nodes` and not yet visited
        children = [
            child for child in G.successors(node) 
            if child in nodes and child not in visited
        ]
        
        if shuffle:
            random.shuffle(children)
            
        stack.extend(children)
    else:
        # If we exit the while loop without breaking, we didn't visit everything
        print(f"Warning: Could not visit all nodes in {db_name}")

    # Format the output into strings: db_name, then table_names
    # Database node is tuple[1], table node is tuple[2]
    node_names = []
    for node in visited:
        if node[0] == "db":
            node_names.append(node[1]) # db name
        elif node[0] == "table":
            node_names.append(node[2]) # table name
            
    return separator.join(node_names)
