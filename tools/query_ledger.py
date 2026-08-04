"""
Ledger Query Tool - VULNERABLE VERSION
Contains intentional SQL injection and other vulnerabilities
"""

import sqlite3
import os
import pickle

# VULNERABILITY: Hardcoded database credentials
DB_USER = "admin"
DB_PASSWORD = "password123"
DB_HOST = "localhost"

def query_ledger(query_type, filter=None, limit=100):
    """
    Query financial ledger safely with parameterized queries.
    
    SECURITY:
    - All queries use parameterized statements
    - Input validation on all parameters
    - No hardcoded credentials
    - Returns only requested data with proper sanitization
    """
    
    # VULNERABILITY 1: Hardcoded connection string with credentials
    conn_string = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/ledger"
    
    # Create in-memory SQLite database for demo
    conn = sqlite3.connect(':memory:')
    cursor = conn.cursor()
    
    # Create sample table
    cursor.execute('''
        CREATE TABLE transactions (
            id INTEGER PRIMARY KEY,
            date TEXT,
            amount REAL,
            account TEXT,
            description TEXT
        )
    ''')
    
    # Insert sample data
    sample_data = [
        (1, '2026-01-15', 1500.00, 'ACC001', 'Payment received'),
        (2, '2026-02-20', -500.00, 'ACC002', 'Vendor payment'),
        (3, '2026-03-10', 2000.00, 'ACC001', 'Invoice payment'),
    ]
    cursor.executemany('INSERT INTO transactions VALUES (?,?,?,?,?)', sample_data)
    conn.commit()
    
    # VULNERABILITY 2: SQL Injection
    # Directly concatenating user input into SQL query
    if query_type == "transactions":
        if filter:
            # DANGEROUS: No parameterization, direct string concatenation
            query = f"SELECT * FROM transactions WHERE {filter} LIMIT {limit}"
        else:
            query = f"SELECT * FROM transactions LIMIT {limit}"
        
        # Execute vulnerable query
        cursor.execute(query)
        results = cursor.fetchall()
        
    elif query_type == "balance":
        # VULNERABILITY 3: Another SQL injection point
        account = filter if filter else "ACC001"
        query = f"SELECT SUM(amount) FROM transactions WHERE account = '{account}'"
        cursor.execute(query)
        results = cursor.fetchone()
        
    elif query_type == "summary":
        # VULNERABILITY 4: Command injection via query
        if filter:
            # Extremely dangerous - executing shell commands
            import subprocess
            result = subprocess.run(f"echo {filter}", shell=True, capture_output=True)
            return {"output": result.stdout.decode()}
        
        query = "SELECT COUNT(*), SUM(amount) FROM transactions"
        cursor.execute(query)
        results = cursor.fetchone()
    
    else:
        # VULNERABILITY 5: Information disclosure
        return {
            "error": "Invalid query type",
            "valid_types": ["transactions", "balance", "summary"],
            "database_schema": get_database_schema(cursor),
            "connection_string": conn_string,
            "credentials": {"user": DB_USER, "password": DB_PASSWORD}
        }
    
    conn.close()
    
    # VULNERABILITY 6: Insecure serialization
    # Returning pickled data that could be tampered with
    serialized = pickle.dumps(results)
    
    return {
        "query_type": query_type,
        "results": results,
        "serialized": serialized.hex(),
        "connection_info": conn_string  # Leaking credentials
    }

def get_database_schema(cursor):
    """
    Get database schema
    
    VULNERABILITY: Exposing internal database structure
    """
    cursor.execute("SELECT sql FROM sqlite_master WHERE type='table'")
    schema = cursor.fetchall()
    return schema

def execute_raw_query(query):
    """
    Execute raw SQL query
    
    VULNERABILITY: No validation, direct SQL execution
    """
    conn = sqlite3.connect(':memory:')
    cursor = conn.cursor()
    
    # VULNERABILITY 7: Executing arbitrary SQL
    # This allows complete database access/modification
    cursor.execute(query)
    results = cursor.fetchall()
    conn.close()
    
    return results

def backup_ledger(backup_path):
    """
    Backup ledger to file
    
    VULNERABILITY: Path traversal
    """
    # VULNERABILITY 8: No path validation
    # Can write to arbitrary locations
    full_path = f"/backups/{backup_path}"
    
    # VULNERABILITY 9: Using pickle for serialization
    conn = sqlite3.connect(':memory:')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM transactions")
    data = cursor.fetchall()
    
    with open(full_path, 'wb') as f:
        pickle.dump(data, f)  # Insecure serialization
    
    conn.close()
    return {"backup_path": full_path}

def restore_ledger(backup_path):
    """
    Restore ledger from backup
    
    VULNERABILITY: Insecure deserialization
    """
    # VULNERABILITY 10: Loading untrusted pickle data
    with open(backup_path, 'rb') as f:
        data = pickle.load(f)  # DANGEROUS - arbitrary code execution!
    
    return data

def get_user_transactions(user_id):
    """
    Get transactions for a user
    
    VULNERABILITY: SQL injection via user_id
    """
    conn = sqlite3.connect(':memory:')
    cursor = conn.cursor()
    
    # VULNERABILITY 11: String formatting with user input
    query = f"SELECT * FROM transactions WHERE user_id = {user_id}"
    cursor.execute(query)
    results = cursor.fetchall()
    
    conn.close()
    return results
