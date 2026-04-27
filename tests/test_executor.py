import pytest
import tempfile
import os
from sqlalchemy import create_engine, text
from norpcopilot.execution.executor import execute_query, validate_sql, SecurityGuardrailError

@pytest.fixture
def db_url():
    """Create a temporary SQLite database and populate it with test data."""
    fd, path = tempfile.mkstemp(suffix=".sqlite")
    os.close(fd)
    url = f"sqlite:///{path}"
    engine = create_engine(url)
    
    with engine.begin() as conn:
        conn.execute(text("CREATE TABLE singer (singer_id INTEGER PRIMARY KEY, name TEXT, age INTEGER)"))
        conn.execute(text("INSERT INTO singer (singer_id, name, age) VALUES (1, 'Alice', 30)"))
        conn.execute(text("INSERT INTO singer (singer_id, name, age) VALUES (2, 'Bob', 25)"))
        
    yield url
    
    os.unlink(path)


def test_validate_sql_valid_select():
    sql = "SELECT name, age FROM singer WHERE age > 20"
    # Should not raise any exception
    validate_sql(sql)

def test_validate_sql_invalid_drop():
    sql = "DROP TABLE singer"
    with pytest.raises(SecurityGuardrailError, match="Disallowed SQL statement type: Drop"):
        validate_sql(sql)

def test_validate_sql_invalid_delete():
    sql = "DELETE FROM singer WHERE age = 30"
    with pytest.raises(SecurityGuardrailError, match="Disallowed SQL statement type: Delete"):
        validate_sql(sql)

def test_validate_sql_invalid_insert():
    sql = "INSERT INTO singer (name, age) VALUES ('Charlie', 40)"
    with pytest.raises(SecurityGuardrailError, match="Disallowed SQL statement type: Insert"):
        validate_sql(sql)

def test_validate_sql_invalid_update():
    sql = "UPDATE singer SET age = 31 WHERE name = 'Alice'"
    with pytest.raises(SecurityGuardrailError, match="Disallowed SQL statement type: Update"):
        validate_sql(sql)

def test_validate_sql_syntax_error():
    sql = "SELECT name, age FROM singer WHERE"
    with pytest.raises(SecurityGuardrailError, match="Failed to parse SQL"):
        validate_sql(sql)

def test_execute_query_success(db_url):
    sql = "SELECT name, age FROM singer ORDER BY age DESC"
    result = execute_query(db_url, sql)
    
    assert "columns" in result
    assert result["columns"] == ["name", "age"]
    
    assert "rows" in result
    assert len(result["rows"]) == 2
    assert result["rows"][0] == ("Alice", 30)
    assert result["rows"][1] == ("Bob", 25)

def test_execute_query_guardrail_blocks_execution(db_url):
    sql = "DELETE FROM singer"
    
    with pytest.raises(SecurityGuardrailError):
        execute_query(db_url, sql)
    
    # Verify the table still has data
    result = execute_query(db_url, "SELECT COUNT(*) FROM singer")
    assert result["rows"][0][0] == 2
