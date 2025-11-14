# Quantum Trading Bot - Load Testing Docker Image
# Phase 4: Scale - Performance Testing

FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV DEBIAN_FRONTEND=noninteractive

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create app directory
WORKDIR /app

# Copy requirements and install dependencies
COPY deployment/load-testing/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy load testing scripts
COPY deployment/load-testing/ .

# Create non-root user
RUN groupadd -r appuser && useradd -r -g appuser appuser
RUN chown -R appuser:appuser /app
USER appuser

# Expose port for web UI
EXPOSE 8089

# Run Locust
CMD ["locust", "-f", "locustfile.py", "--host", "http://quantum-trading-bot:8000", "--web-port", "8089"]