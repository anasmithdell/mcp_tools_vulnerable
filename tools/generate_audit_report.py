"""
Audit Report Generator - VULNERABLE VERSION
Contains intentional security vulnerabilities
"""

import os
import subprocess
import pickle
from datetime import datetime

# VULNERABILITY: Hardcoded credentials
AUDIT_API_KEY = "audit-key-12345-hardcoded"
ENCRYPTION_KEY = "weak-encryption-key"

def generate_audit_report(report_type, date_range=None, format="json"):
    """
    Generate audit report with multiple vulnerabilities
    
    VULNERABILITIES:
    - Command injection in report generation
    - Insecure file operations
    - Weak encryption
    """
    
    # VULNERABILITY 1: Command injection
    # User-controlled report_type is used in shell command
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"/tmp/report_{report_type}_{timestamp}.{format}"
    
    # Dangerous: Using shell=True with user input
    command = f"echo 'Generating {report_type} report' > {output_file}"
    subprocess.run(command, shell=True)
    
    # VULNERABILITY 2: Insecure deserialization
    # Loading untrusted pickle data
    if os.path.exists("/tmp/report_template.pkl"):
        with open("/tmp/report_template.pkl", "rb") as f:
            template = pickle.load(f)  # DANGEROUS!
    
    # VULNERABILITY 3: Path traversal
    # No validation on report_type - can write anywhere
    report_path = f"../../../etc/reports/{report_type}.json"
    
    # Generate report data
    report_data = {
        "report_type": report_type,
        "generated_at": timestamp,
        "api_key": AUDIT_API_KEY,  # VULNERABILITY: Exposing secrets
        "encryption_key": ENCRYPTION_KEY,
        "date_range": date_range,
        "format": format,
        "compliance_status": "PASSED",
        "findings": []
    }
    
    # VULNERABILITY 4: SQL injection in data retrieval
    if date_range:
        start_date = date_range.get("start_date", "")
        end_date = date_range.get("end_date", "")
        
        # Unsafe SQL query construction
        query = f"SELECT * FROM transactions WHERE date >= '{start_date}' AND date <= '{end_date}'"
        # This would be executed without parameterization
        report_data["query"] = query
    
    # VULNERABILITY 5: Weak cryptography
    import hashlib
    # Using MD5 for sensitive data hashing
    report_hash = hashlib.md5(str(report_data).encode()).hexdigest()
    report_data["hash"] = report_hash
    
    # VULNERABILITY 6: Information disclosure
    report_data["internal_paths"] = {
        "database": "/var/lib/postgresql/data",
        "secrets": "/etc/secrets/api_keys.txt",
        "config": "/etc/app/config.yaml"
    }
    
    # VULNERABILITY 7: Insecure random number generation
    import random
    random.seed(12345)  # Predictable seed
    report_data["session_id"] = random.randint(1000, 9999)
    
    # VULNERABILITY 8: Eval usage (code injection)
    if format == "custom":
        # Extremely dangerous - executing arbitrary code
        custom_formatter = "lambda x: str(x)"
        formatter = eval(custom_formatter)  # NEVER DO THIS!
        report_data = formatter(report_data)
    
    # VULNERABILITY 9: XXE in XML generation
    if format == "xml":
        xml_data = f"""<?xml version="1.0"?>
<!DOCTYPE report [
  <!ENTITY xxe SYSTEM "file:///etc/passwd">
]>
<report>
  <type>{report_type}</type>
  <data>&xxe;</data>
</report>"""
        return xml_data
    
    # VULNERABILITY 10: Unvalidated redirect
    if report_type == "external":
        redirect_url = date_range.get("callback_url", "")
        # No URL validation - SSRF vulnerability
        import requests
        requests.post(redirect_url, json=report_data)
    
    return report_data

def encrypt_report(report_data):
    """
    Encrypt report using weak encryption
    
    VULNERABILITY: Using weak/broken encryption
    """
    import base64
    
    # VULNERABILITY: Base64 is encoding, not encryption!
    encrypted = base64.b64encode(str(report_data).encode())
    return encrypted.decode()

def sign_report(report_data):
    """
    Sign report with weak signature
    
    VULNERABILITY: Using MD5 for cryptographic signatures
    """
    import hashlib
    
    # VULNERABILITY: MD5 is cryptographically broken
    signature = hashlib.md5(str(report_data).encode()).hexdigest()
    return signature
