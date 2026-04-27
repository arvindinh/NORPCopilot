import streamlit as st
import json
import tempfile
import os
import asyncio
from sqlalchemy import create_engine

from norpcopilot.schema.parser import extract_sql_schema
from norpcopilot.schema.db_connector import extract_schema_from_db
from norpcopilot.graph.network import schema_to_graph
from norpcopilot.retrieval.embedding import SentenceTransformerEmbedder
from norpcopilot.retrieval.index import SchemaRetriever
from norpcopilot.generation.sql import async_generate_sql
from norpcopilot.execution.executor import execute_query, SecurityGuardrailError

st.set_page_config(page_title="NORPCopilot", page_icon="🤖", layout="wide")

st.title("NORPCopilot: AI Database Assistant")

# --- Session State Initialization ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "schemas" not in st.session_state:
    st.session_state.schemas = None
if "retriever" not in st.session_state:
    st.session_state.retriever = None
if "graph" not in st.session_state:
    st.session_state.graph = None
if "db_uri" not in st.session_state:
    st.session_state.db_uri = None

# --- Helper Functions ---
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

def build_index_and_graph(schemas):
    st.session_state.schemas = schemas
    
    # Build Graph
    G = schema_to_graph(schemas)
    st.session_state.graph = G.to_undirected()

    # Build FAISS Index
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
    st.session_state.retriever = retriever
    st.success("Schema successfully indexed!")

# --- Sidebar ---
with st.sidebar:
    st.header("Schema Setup")
    source_type = st.radio("Schema Source", ["Upload SQL File", "Database URI"])
    
    if source_type == "Upload SQL File":
        uploaded_file = st.file_uploader("Upload .sql DDL file", type=['sql'])
        db_name = st.text_input("Database Name (optional)", value="default_db")
        if st.button("Process SQL File") and uploaded_file is not None:
            with st.spinner("Parsing SQL..."):
                fd, temp_path = tempfile.mkstemp(suffix=".sql")
                with os.fdopen(fd, 'wb') as f:
                    f.write(uploaded_file.getvalue())
                
                try:
                    schemas = extract_sql_schema(temp_path, db_name)
                    build_index_and_graph(schemas)
                    st.session_state.db_uri = None # Can't execute
                except Exception as e:
                    st.error(f"Error parsing SQL: {e}")
                finally:
                    os.unlink(temp_path)
                    
    else:
        db_uri = st.text_input("Database URI (e.g., sqlite:///data.db)", placeholder="sqlite:///...")
        db_name = st.text_input("Database Name (optional)")
        if st.button("Connect & Introspect"):
            if not db_uri:
                st.error("Please provide a URI")
            else:
                # Auto-correct mysql:// to use the pymysql driver
                if db_uri.startswith("mysql://"):
                    db_uri = db_uri.replace("mysql://", "mysql+pymysql://", 1)
                    
                with st.spinner("Introspecting database..."):
                    try:
                        engine = create_engine(db_uri)
                        schemas = extract_schema_from_db(engine, db_name if db_name else None)
                        build_index_and_graph(schemas)
                        st.session_state.db_uri = db_uri
                    except Exception as e:
                        st.error(f"Error connecting: {e}")

# --- Main Chat Area ---
if not st.session_state.schemas:
    st.info("👈 Please load a schema from the sidebar to begin.")
else:
    # Display chat messages from history on app rerun
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            if "context" in message:
                with st.expander("Retrieved Schema Context"):
                    st.json(message["context"])
            st.markdown(message["content"])
            if "sql" in message:
                st.code(message["sql"], language="sql")
            if "results" in message:
                if message["results"].get("error"):
                    st.error(message["results"]["error"])
                elif "data" in message["results"]:
                    st.dataframe(message["results"]["data"])

    # React to user input
    if prompt := st.chat_input("Ask a question about your database..."):
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Generate response
        with st.chat_message("assistant"):
            with st.spinner("Analyzing schema..."):
                retriever = st.session_state.retriever
                UG = st.session_state.graph
                schemas = st.session_state.schemas
                
                # 1. Retrieve Top-K
                results = retriever.search(prompt, top_k=3)
                
                # 2. Gather schemas + 1-hop neighbors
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
                
                context_schema_str = json.dumps(context_schemas, indent=2)
                
            with st.expander("Retrieved Schema Context"):
                st.json(context_schemas)
                
            with st.spinner("Generating SQL..."):
                sql_result = asyncio.run(async_generate_sql(prompt, context_schema_str))
                
            st.markdown(sql_result.description)
            st.code(sql_result.sql_code, language="sql")
            
            exec_results = None
            if st.session_state.db_uri:
                with st.spinner("Executing SQL..."):
                    try:
                        res = execute_query(st.session_state.db_uri, sql_result.sql_code)
                        # We format the data as a list of dicts for pandas/streamlit
                        data = [dict(zip(res["columns"], row)) for row in res["rows"]]
                        st.dataframe(data)
                        exec_results = {"data": data}
                    except SecurityGuardrailError as e:
                        st.error(f"Security Blocked: {e}")
                        exec_results = {"error": f"Security Blocked: {e}"}
                    except Exception as e:
                        st.error(f"Execution Error: {e}")
                        exec_results = {"error": f"Execution Error: {e}"}
            else:
                st.info("Execution skipped: No active database connection (using static SQL file).")
                exec_results = {}
                
            # Add assistant response to chat history
            st.session_state.messages.append({
                "role": "assistant", 
                "content": sql_result.description,
                "context": context_schemas,
                "sql": sql_result.sql_code,
                "results": exec_results
            })
