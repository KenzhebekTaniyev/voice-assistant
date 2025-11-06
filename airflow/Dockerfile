FROM apache/airflow:2.8.1-python3.11

USER root
# Install git and curl
RUN apt-get update && apt-get install -y git curl \
    && rm -rf /var/lib/apt/lists/*

# Prepare weather data directory with correct permissions
RUN mkdir -p /opt/airflow/docs/weather \
    && touch /opt/airflow/docs/weather/daily_weather.json \
    && chown -R airflow /opt/airflow/docs/weather \
    && chmod -R 755 /opt/airflow/docs/weather

# Switch back to airflow user for safe runtime
USER airflow

# Install Python dependencies
COPY requirements.txt /requirements.txt
RUN pip install --no-cache-dir -r /requirements.txt

# Airflow configurations
ENV AIRFLOW__CORE__LOAD_EXAMPLES=False
ENV AIRFLOW_HOME=/opt/airflow
WORKDIR $AIRFLOW_HOME
