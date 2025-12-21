import string
import time
import kafka
import influxdb_client
import json
import os
from influxdb_client.client.write_api import SYNCHRONOUS

# Read configuration from environment variables
token = os.getenv('INFLUXDB_TOKEN')
if not token:
    # Fallback to reading from file if INFLUXDB_TOKEN_FILE is set
    token_file = os.getenv('INFLUXDB_TOKEN_FILE', '/run/secrets/influxdb2-admin-token')
    with open(token_file, 'r') as f:
        token = f.read().strip()

bucket = os.getenv('INFLUXDB_BUCKET', 'weather_data_bucket')
org = os.getenv('INFLUXDB_ORG', 'digital-twin-org')
url = os.getenv('INFLUXDB_URL', 'http://influxdb:8086')

def get_sensor_position(sensor_id):
    # Mappa fittizia di posizioni dei sensori
    sensor_positions = {
        "SENSOR_01": (42.36687577197939, 13.340578618518894), # Laquila coppito
        "SENSOR_02": (42.3716, 13.3598), # laquila pettino
        "SENSOR_03": (42.3507, 13.3967), # laquila centro
        "SENSOR_04": (42.3407, 13.4257), # laquila palombara

    }
    return sensor_positions.get(sensor_id, (0.0, 0.0))  # Default a (0.0, 0.0) se non trovato

if (__name__ == "__main__"):
    # Wait for Kafka to be ready
    max_retries = 30
    retry_count = 0
    consumer = None
    print("Connecting to Kafka...")
    while retry_count < max_retries:
        try:
            consumer = kafka.KafkaConsumer(
                'data_to_digital_twin', 
                bootstrap_servers=['kafka:9092'],
                auto_offset_reset='earliest',
                enable_auto_commit=True,
                group_id='data',
                value_deserializer=lambda x: json.loads(x.decode('utf-8')),
                connections_max_idle_ms=540000,
                request_timeout_ms=40000
            )
            print("Successfully connected to Kafka")
            break
        except Exception as e:
            retry_count += 1
            print(f"Failed to connect to Kafka (attempt {retry_count}/{max_retries}): {e}")
            if retry_count < max_retries:
                time.sleep(1)
            else:
                raise
    
    if consumer is None:
        raise Exception("Could not connect to Kafka after maximum retries")

    print("Starting Digital Twin Engine...")

    client = influxdb_client.InfluxDBClient(
   url=url,
   token=token,
   org=org
)
    print("Connected to InfluxDB")
    write_api = client.write_api(write_options=SYNCHRONOUS)
    # receive kafka stream data from microservices
    
    for msg in consumer:
            a = msg.value
            sensorId = a['sensor_id']
            temperature = a['temperature']
            humidity = a['humidity']
            rain_intensity = a['rain_intensity']    
            wind = a['wind']
            pressure = a['pressure']
            timestamp = a['timestamp']
            position = get_sensor_position(sensorId)
            data = {
                "measurement": sensorId,
                "fields": {
                    "temperature": temperature,
                    "humidity": humidity,
                    "rain_intensity": rain_intensity,
                    "wind": wind,
                    "pressure": pressure,
                    "latitude": position[0],
                    "longitude": position[1]
                },
                "time": timestamp
            }
            write_api.write(bucket=bucket, org=org, record=data)
            print (msg)
    print("Digital Twin Engine Stopped.")
    while True:
          time.sleep(1)

