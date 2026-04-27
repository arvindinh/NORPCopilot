import pytest
from sqlalchemy import create_engine
from norpcopilot.schema.db_connector import extract_schema_from_db

def test_extract_schema_from_sqlite():
    # Use an in-memory SQLite database
    engine = create_engine('sqlite:///:memory:')
    with engine.begin() as conn:
        conn.exec_driver_sql('CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT)')
        conn.exec_driver_sql('CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER, amount REAL, FOREIGN KEY(user_id) REFERENCES users(id))')

    schema = extract_schema_from_db(engine, db_name='test_db')
    
    assert 'test_db' in schema
    tables = schema['test_db']
    assert len(tables) == 2
    
    # Find the tables
    users_table = next((t for t in tables if t['name'] == 'users'), None)
    orders_table = next((t for t in tables if t['name'] == 'orders'), None)
    
    assert users_table is not None
    assert orders_table is not None
    
    # Check users table
    assert len(users_table['columns']) == 2
    user_id_col = next((c for c in users_table['columns'] if c['name'] == 'id'), None)
    assert user_id_col['primary_key'] is True
    assert user_id_col['type'] == 'INTEGER'
    
    # Check orders table
    assert len(orders_table['columns']) == 3
    order_user_id_col = next((c for c in orders_table['columns'] if c['name'] == 'user_id'), None)
    assert 'foreign_key' in order_user_id_col
    assert order_user_id_col['foreign_key']['table'] == 'users'
    assert order_user_id_col['foreign_key']['column'] == 'id'
