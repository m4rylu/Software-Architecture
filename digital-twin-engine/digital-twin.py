import time
import kafka
import influxdb_client
import json
from influxdb_client.client.write_api import SYNCHRONOUS

bucket = "weather_data_bucket"
org = "digital-twin-org"
token = "7JZEGN4ZmZWtIDzoQa_HIYI4oB3CZ1YZttcGQHvv0flQjdDXdW_g_53XCgM6czT5O1gJ8CSDjoZQX32FbeosUg=="
# Store the URL of your InfluxDB instance
url="http://influxdb:8086"

if (__name__ == "__main__"):
    # Wait for Kafka to be ready
    max_retries = 30
    retry_count = 0
    consumer = None
    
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
            data = f"weather_data,sensor_id={sensorId} temperature={temperature},humidity={humidity},rain_intensity={rain_intensity},wind={wind},pressure={pressure}"
            write_api.write(bucket=bucket, org=org, record=data)
            print (msg)
    print("Digital Twin Engine Stopped.")
    while True:
          time.sleep(1)