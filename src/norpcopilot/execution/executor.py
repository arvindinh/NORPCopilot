import sqlglot
from sqlglot.expressions import Select
from sqlalchemy import create_engine, text
from typing import Dict, Any, List

class SecurityGuardrailError(Exception):
    """Exception raised when a query fails security checks."""
    pass

def validate_sql(sql: str) -> None:
    """
    Validates that a given SQL string only contains SELECT statements.
    Raises SecurityGuardrailError if it contains any other types of statements
    (e.g., DROP, DELETE, UPDATE, INSERT) or if it's invalid SQL.
    """
    try:
        parsed = sqlglot.parse(sql)
    except sqlglot.errors.ParseError as e:
        raise SecurityGuardrailError(f"Failed to parse SQL: {e}")

    if not parsed:
        raise SecurityGuardrailError("No valid SQL statements found.")

    for statement in parsed:
        if statement is None:
            continue
        # We must ensure the root statement is a SELECT
        if not isinstance(statement, Select):
            raise SecurityGuardrailError(
                f"Disallowed SQL statement type: {type(statement).__name__}. Only SELECT is allowed."
            )

def execute_query(db_url: str, sql: str) -> Dict[str, Any]:
    """
    Executes a SQL query against the given database URL.
    Validates the query before execution to ensure it's safe (read-only).
    
    Returns a dictionary containing:
    - 'columns': List of column names
    - 'rows': List of tuples containing the row data
    """
    # 1. Run Guardrails
    validate_sql(sql)
    
    # 2. Execute
    engine = create_engine(db_url)
    try:
        with engine.connect() as connection:
            result = connection.execute(text(sql))
            columns = list(result.keys())
            rows = [tuple(row) for row in result.fetchall()]
            
            return {
                "columns": columns,
                "rows": rows
            }
    except Exception as e:
        raise Exception(f"Failed to execute query: {e}")
