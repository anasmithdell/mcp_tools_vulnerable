# Dockerfile for Vulnerable MCP Tools Server
# ⚠️ FOR DEMONSTRATION PURPOSES ONLY

FROM python:3.9-slim

# VULNERABILITY: Running as root
USER root

WORKDIR /app

# Copy application files
COPY requirements.txt .
COPY main.py .
COPY tools/ ./tools/

# VULNERABILITY: Installing vulnerable dependencies
RUN pip install --no-cache-dir -r requirements.txt

# VULNERABILITY: Overly permissive file permissions
RUN chmod 777 /app

# VULNERABILITY: Hardcoded secrets in environment
ENV DB_PASSWORD="admin123"
ENV API_KEY="sk-prod-hardcoded-key-12345"

# VULNERABILITY: Running on privileged port as root
EXPOSE 8080

# VULNERABILITY: No health checks or security scanning
CMD ["python", "mcp_server.py"]
