import json
import os
import tempfile

from norpcopilot.schema.parser import extract_sql_schema

def write_temp_sql(sql_text):
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".sql")
    tmp.write(sql_text.encode("utf-8"))
    tmp.close()
    return tmp.name

def test_tables_extracted():
    sql = """
    CREATE TABLE users (
        id INT,
        PRIMARY KEY (id)
    );

    CREATE TABLE posts (
        id INT,
        user_id INT
    );
    """
    path = write_temp_sql(sql)

    schema = extract_sql_schema(path, "testdb")

    tables = [t["name"] for t in schema["testdb"]]

    assert "users" in tables
    assert "posts" in tables

def test_columns_extracted():
    sql = """
    CREATE TABLE users (
        id INT,
        name VARCHAR(255),
        PRIMARY KEY (id)
    );
    """
    path = write_temp_sql(sql)

    schema = extract_sql_schema(path, "testdb")

    users = next(t for t in schema["testdb"] if t["name"] == "users")
    cols = [c["name"] for c in users["columns"]]

    assert "id" in cols
    assert "name" in cols

def test_primary_key_detected():
    sql = """
    CREATE TABLE users (
        id INT,
        name VARCHAR(255),
        PRIMARY KEY (id)
    );
    """
    path = write_temp_sql(sql)

    schema = extract_sql_schema(path, "testdb")

    users = next(t for t in schema["testdb"] if t["name"] == "users")

    pk_col = next(c for c in users["columns"] if c["name"] == "id")

    assert pk_col["primary_key"] is True

def test_foreign_key_from_alter():
    sql = """
    CREATE TABLE users (
        id INT,
        PRIMARY KEY (id)
    );

    CREATE TABLE posts (
        id INT,
        user_id INT
    );

    ALTER TABLE posts
        ADD CONSTRAINT fk_posts_user
        FOREIGN KEY (user_id)
        REFERENCES users (id);
    """

    path = write_temp_sql(sql)

    schema = extract_sql_schema(path, "testdb")

    posts = next(t for t in schema["testdb"] if t["name"] == "posts")

    fk_col = next(c for c in posts["columns"] if c["name"] == "user_id")

    assert fk_col["foreign_key"]["table"] == "users"
    assert fk_col["foreign_key"]["column"] == "id"

def test_multiple_foreign_keys():
    sql = """
    CREATE TABLE users (
        id INT,
        PRIMARY KEY (id)
    );

    CREATE TABLE products (
        id INT,
        PRIMARY KEY (id)
    );

    CREATE TABLE orders (
        id INT,
        user_id INT,
        product_id INT
    );

    ALTER TABLE orders
        ADD CONSTRAINT fk_orders_user
        FOREIGN KEY (user_id)
        REFERENCES users (id);

    ALTER TABLE orders
        ADD CONSTRAINT fk_orders_product
        FOREIGN KEY (product_id)
        REFERENCES products (id);
    """

    path = write_temp_sql(sql)

    schema = extract_sql_schema(path, "testdb")

    orders = next(t for t in schema["testdb"] if t["name"] == "orders")

    user_fk = next(c for c in orders["columns"] if c["name"] == "user_id")
    product_fk = next(c for c in orders["columns"] if c["name"] == "product_id")

    assert user_fk["foreign_key"]["table"] == "users"
    assert product_fk["foreign_key"]["table"] == "products"

def test_column_types():
    sql = """
    CREATE TABLE test_table (
        id BIGINT,
        name VARCHAR(255),
        created DATETIME,
        PRIMARY KEY (id)
    );
    """

    path = write_temp_sql(sql)

    schema = extract_sql_schema(path, "testdb")

    table = next(t for t in schema["testdb"] if t["name"] == "test_table")

    types = {c["name"]: c["type"] for c in table["columns"]}

    assert types["id"] == "bigint"
    assert "varchar" in types["name"]