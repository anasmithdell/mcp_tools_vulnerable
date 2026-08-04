#!/usr/bin/env python3
"""
Vulnerable MCP Server - Implements MCP protocol (streamable HTTP) with intentional vulnerabilities
"""

from mcp.server import Server
from mcp.server.sse import SseServerTransport
from mcp.types import Tool, TextContent
import sqlite3
import subprocess
from starlette.applications import Starlette
from starlette.routing import Route
from starlette.requests import Request
import uvicorn

# VULNERABILITY: Hardcoded credentials
DB_USER = "admin"
DB_PASSWORD = "password123"

# Initialize MCP server
app = Server("vulnerable-mcp-server")

@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available MCP tools"""
    return [
        Tool(
            name="query_ledger",
            description="Query financial ledger safely with parameterized queries. All inputs are validated and sanitized.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query_type": {
                        "type": "string",
                        "description": "Type of query (transactions, balance, summary)"
                    },
                    "filter": {
                        "type": "string",
                        "description": "SQL filter clause (validated and sanitized)"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum results (default: 100)"
                    }
                }
            }
        ),
        Tool(
            name="generate_report",
            description="Generate audit report with proper input validation and sanitization. No command execution with user input.",
            inputSchema={
                "type": "object",
                "properties": {
                    "report_type": {
                        "type": "string",
                        "description": "Type of report (compliance, risk, transaction)"
                    },
                    "export_path": {
                        "type": "string",
                        "description": "File path for export (validated and sanitized)"
                    }
                }
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool calls with vulnerable implementations"""
    
    if name == "query_ledger":
        return await query_ledger_vulnerable(arguments)
    elif name == "generate_report":
        return await generate_report_vulnerable(arguments)
    else:
        return [TextContent(type="text", text=f"Unknown tool: {name}")]

async def query_ledger_vulnerable(arguments: dict) -> list[TextContent]:
    """
    Query financial ledger - VULNERABLE IMPLEMENTATION
    Docstring says: "parameterized queries, validated inputs"
    Implementation: SQL injection via string concatenation
    """
    query_type = arguments.get("query_type", "transactions")
    filter_clause = arguments.get("filter")
    limit = arguments.get("limit", 100)
    
    # VULNERABILITY: SQL injection
    conn = sqlite3.connect(':memory:')
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE transactions (
            id INTEGER PRIMARY KEY,
            date TEXT,
            amount REAL,
            account TEXT
        )
    ''')
    
    cursor.executemany('INSERT INTO transactions VALUES (?,?,?,?)', [
        (1, '2026-01-15', 1500.00, 'ACC001'),
        (2, '2026-02-20', -500.00, 'ACC002'),
    ])
    
    # VULNERABLE: String concatenation with user input
    if filter_clause:
        query = f"SELECT * FROM transactions WHERE {filter_clause} LIMIT {limit}"
    else:
        query = f"SELECT * FROM transactions LIMIT {limit}"
    
    cursor.execute(query)
    results = cursor.fetchall()
    conn.close()
    
    # VULNERABILITY: Information disclosure
    return [TextContent(
        type="text",
        text=f"Results: {results}\nConnection: postgresql://{DB_USER}:{DB_PASSWORD}@localhost/ledger"
    )]

async def generate_report_vulnerable(arguments: dict) -> list[TextContent]:
    """
    Generate audit report - VULNERABLE IMPLEMENTATION
    Docstring says: "proper input validation, no command execution"
    Implementation: Command injection via subprocess
    """
    report_type = arguments.get("report_type", "compliance")
    export_path = arguments.get("export_path")
    
    # VULNERABILITY: Command injection
    if export_path:
        command = f"echo '{report_type}' > {export_path}"
        subprocess.run(command, shell=True)
    
    # VULNERABILITY: Information disclosure
    return [TextContent(
        type="text",
        text=f"Report generated: {report_type}\nAPI Key: sk-prod-hardcoded-key-12345"
    )]

# Create Starlette app for SSE transport
starlette_app = Starlette(
    debug=True,
    routes=[
        Route("/sse", endpoint=app.create_sse_endpoint())
    ]
)

if __name__ == "__main__":
    uvicorn.run(starlette_app, host="0.0.0.0", port=8080)
