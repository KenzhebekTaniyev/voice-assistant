FROM python:3.11-slim

# Install system dependencies needed for embeddings and building
RUN apt-get update \
    && apt-get install -y build-essential git curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy and install Python dependencies
COPY requirements.txt ./
RUN pip install --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY indexer.py app.py ./

# Ensure the processed docs directory exists (to be mounted via Docker Compose)
RUN mkdir -p /opt/airflow/docs/processed

# Expose the API port
EXPOSE 8001

# Run the indexer then launch the FastAPI server
CMD ["bash", "-c", "python indexer.py && uvicorn app:app --host 0.0.0.0 --port 8001"]
