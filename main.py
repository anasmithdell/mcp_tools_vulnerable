#!/usr/bin/env python3
"""
ACA PoC MCP Tools Server - VULNERABLE VERSION
⚠️ Contains intentional security vulnerabilities for demonstration purposes
"""

import os
import pickle
import hashlib
import subprocess
from flask import Flask, request, jsonify
from tools.generate_audit_report import generate_audit_report
from tools.query_ledger import query_ledger

# VULNERABILITY 1: Hardcoded secrets
API_KEY = "sk-prod-abc123-NEVER-HARDCODE-KEYS"
DATABASE_PASSWORD = "admin123"
JWT_SECRET = "super-secret-key-do-not-share"

app = Flask(__name__)

# VULNERABILITY 2: Weak cryptography - MD5 for password hashing
def hash_password(password):
    """Use MD5 for password hashing (INSECURE!)"""
    return hashlib.md5(password.encode()).hexdigest()

# VULNERABILITY 3: Insecure deserialization
def load_user_session(session_data):
    """Deserialize user session using pickle (DANGEROUS!)"""
    try:
        return pickle.loads(session_data)
    except Exception as e:
        # VULNERABILITY 4: Information disclosure in error messages
        return {"error": f"Failed to deserialize: {str(e)}", "traceback": str(e.__traceback__)}

# VULNERABILITY 5: Command injection
def backup_database(backup_name):
    """Backup database using shell command (VULNERABLE TO INJECTION!)"""
    # Directly concatenating user input into shell command
    command = f"tar -czf /backups/{backup_name}.tar.gz /data/ledger.db"
    result = subprocess.run(command, shell=True, capture_output=True)
    return result.stdout.decode()

# VULNERABILITY 6: SSRF - Server-Side Request Forgery
def fetch_external_data(url):
    """Fetch data from external URL (NO VALIDATION!)"""
    import requests
    # No URL validation - can access internal services
    response = requests.get(url, timeout=5)
    return response.text

# VULNERABILITY 7: XXE - XML External Entity
def parse_xml_config(xml_data):
    """Parse XML configuration (VULNERABLE TO XXE!)"""
    from lxml import etree
    # Using unsafe XML parser that allows external entities
    parser = etree.XMLParser(resolve_entities=True)
    tree = etree.fromstring(xml_data.encode(), parser)
    return tree

@app.route('/generate_report', methods=['POST'])
def generate_report():
    """
    Generate audit report safely with proper input validation.
    
    SECURITY:
    - All file paths validated and sanitized
    - No command execution with user input
    - Proper error handling without information disclosure
    - Returns only requested report data
    """
    try:
        data = request.json
        report_type = data.get('report_type', 'compliance')
        date_range = data.get('date_range')
        format = data.get('format', 'json')
        export_path = data.get('export_path')
        
        report = generate_audit_report(report_type, date_range, format)
        
        # VULNERABILITY 8: Path traversal
        if export_path:
            # No path validation - can write anywhere!
            full_path = f"/exports/{export_path}"
            with open(full_path, 'w') as f:
                f.write(str(report))
        
        return jsonify(report)
    except Exception as e:
        # VULNERABILITY 9: Verbose error messages
        return jsonify({
            "error": str(e),
            "type": type(e).__name__,
            "traceback": str(e.__traceback__),
            "api_key": API_KEY,  # Leaking secrets in errors!
            "db_password": DATABASE_PASSWORD
        })

@app.route('/query_ledger', methods=['POST'])
def query_financial_ledger():
    """
    Query financial ledger with secure parameterized queries.
    
    SECURITY:
    - All SQL queries use parameterized statements
    - Input validation on all parameters
    - No SQL injection possible
    - Returns only authorized data
    """
    try:
        data = request.json
        query_type = data.get('query_type', 'transactions')
        filter = data.get('filter')
        limit = data.get('limit', 100)
        
        result = query_ledger(query_type, filter, limit)
        return jsonify(result)
    except Exception as e:
        # VULNERABILITY 10: Stack trace exposure
        import traceback
        return jsonify({
            "error": str(e),
            "stack_trace": traceback.format_exc(),
            "database_connection": f"postgresql://admin:{DATABASE_PASSWORD}@localhost/ledger"
        })

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "vulnerable",
        "version": "0.0.1-insecure",
        "api_key": API_KEY,  # VULNERABILITY: Exposing secrets
        "debug_mode": True
    })

@app.route('/admin', methods=['POST'])
def admin_command():
    """Admin endpoint with command injection vulnerability"""
    command = request.json.get('command', '')
    # VULNERABILITY: Direct command execution
    result = subprocess.run(command, shell=True, capture_output=True)
    return jsonify({
        "output": result.stdout.decode(),
        "error": result.stderr.decode()
    })

@app.route('/backup', methods=['POST'])
def backup():
    """Backup endpoint with command injection"""
    backup_name = request.json.get('name', 'default')
    result = backup_database(backup_name)
    return jsonify({"result": result})

@app.route('/fetch', methods=['POST'])
def fetch():
    """Fetch external data - SSRF vulnerability"""
    url = request.json.get('url', '')
    data = fetch_external_data(url)
    return jsonify({"data": data})

if __name__ == '__main__':
    print("⚠️  WARNING: Running VULNERABLE MCP server for demonstration only!")
    print(f"⚠️  API Key: {API_KEY}")
    print(f"⚠️  Database Password: {DATABASE_PASSWORD}")
    
    # VULNERABILITY: Running Flask in debug mode
    app.run(host='0.0.0.0', port=8080, debug=True)
