import time
from kafka import KafkaConsumer, KafkaProducer
import json

# Consuma dati dal topic 'data' e li inoltra al Digital Twin tramite Kafka con topic 'data_to_digital_twin'

max_retries = 60
retry_count = 0
producer = None
consumer = None

while retry_count < max_retries:
    try:
        producer = KafkaProducer(
            bootstrap_servers=['kafka:9092'],
            value_serializer=lambda v: json.dumps(v).encode('utf-8')  # Serialize data to JSON
        )
        consumer = KafkaConsumer(
            'data',
            bootstrap_servers=['kafka:9092'],
            auto_offset_reset='earliest',  # Start from the earliest message
            enable_auto_commit=True,
            group_id='data',
            value_deserializer=lambda x: json.loads(x.decode('utf-8')),  # Deserialize data from JSON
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

if producer is None or consumer is None:
    raise Exception("Could not connect to Kafka after maximum retries")


def send_to_digital_twin(topic, data):
    producer.send(topic, data)
    producer.flush()


# Kafka Consumer


def process_location_updates():
    print("Waiting for location updates...")
    for message in consumer:
        data = message.value
        send_to_digital_twin('data_to_digital_twin', data)
        print(f"{data}")


if (__name__ == "__main__"):
    print("Starting Weather Service MS...")
    process_location_updates()
    