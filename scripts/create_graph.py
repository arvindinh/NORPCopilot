import networkx as nx

def schema_to_graph(schemas: dict) -> nx.DiGraph:
    G = nx.DiGraph()

    for database, tables in schemas.items():

        # database node
        db_node = ("db", database)
        G.add_node(db_node)

        for table in tables:
            table_name = table["name"]
            table_node = ("table", database, table_name)

            G.add_node(table_node)
            G.add_edge(db_node, table_node)

            for column in table["columns"]:
                fk = column.get("foreign_key")

                if fk:
                    target_table = fk["table"]

                    target_node = ("table", database, target_table)

                    G.add_node(target_node)
                    G.add_edge(table_node, target_node)

    return G