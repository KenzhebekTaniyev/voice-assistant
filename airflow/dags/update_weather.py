from datetime import datetime, timedelta
import os
import json
import requests
from airflow.decorators import dag, task

# Default DAG arguments
default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

# Environment variables
API_KEY = os.getenv('OPENWEATHER_API_KEY')
CITY_NAME = os.getenv('WEATHER_CITY', 'Almaty')
SAVE_PATH = os.getenv('WEATHER_SAVE_PATH', '/opt/airflow/docs/weather/daily_weather.json')

@dag(
    dag_id='update_weather',
    default_args=default_args,
    description='Fetch daily weather and append to JSON file',
    schedule_interval='@daily',
    start_date=datetime(2025, 7, 21),
    catchup=False,
    tags=['weather', 'daily'],
)
def update_weather_dag():
    @task()
    def extract_weather():
        """
        Extract step: call OpenWeatherMap API and return a weather record
        """
        if not API_KEY:
            raise ValueError('OPENWEATHER_API_KEY is not set')
        url = (
            f'https://api.openweathermap.org/data/2.5/weather'
            f'?q={CITY_NAME}&appid={API_KEY}&units=metric'
        )
        response = requests.get(url)
        if response.status_code != 200:
            raise Exception(f'Error fetching weather: {response.status_code} {response.text}')
        data = response.json()
        return {
            'timestamp': datetime.utcnow().isoformat(),
            'city': CITY_NAME,
            'weather': data,
        }

    @task()
    def load_weather(record: dict):
        """
        Load step: append the record to the JSON file at SAVE_PATH
        """
        os.makedirs(os.path.dirname(SAVE_PATH), exist_ok=True)
        try:
            with open(SAVE_PATH, 'r', encoding='utf-8') as f:
                history = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            history = []
        history.append(record)
        with open(SAVE_PATH, 'w', encoding='utf-8') as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
        return SAVE_PATH

    record = extract_weather()
    saved_file = load_weather(record)
    return saved_file

# Instantiate the DAG
dag = update_weather_dag()
