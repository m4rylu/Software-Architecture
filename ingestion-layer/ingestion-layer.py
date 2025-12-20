import asyncio
import json
import logging
import re
import time
import aiocoap.resource as resource
import aiocoap
from kafka import KafkaProducer

# Configure Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("CoAPServer")

max_retries = 30
retry_count = 0
producer = None

while retry_count < max_retries:
    try:
        producer = KafkaProducer(
            bootstrap_servers=['kafka:9092'],
    value_serializer=lambda v: json.dumps(v).encode('utf-8')  # Serialize data to JSON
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

if producer is None:
    raise Exception("Could not connect to Kafka after maximum retries")

def send_to_ms(topic, data):
    producer.send(topic, data)
    producer.flush()

async def main():
    root = resource.Site()
    
    # Simple, static registration. No dynamic paths to fail.
    root.add_resource(['data'], EdgeReceiverDataListener())

    print("✅ Ingestion Layer CoAP Server Started on Port 5684")
    print("   Listening for data")

    # Bind to IPv4 specifically to match typical localhost behavior
    await aiocoap.Context.create_server_context(root, bind=('0.0.0.0', 5684))
    
    await asyncio.get_running_loop().create_future()



class EdgeReceiverDataListener(resource.Resource):
    """
    Handles PUT requests on /data
    """
    
    def __init__(self):
        super().__init__()

    async def render_put(self, request):
        try:
            # 1. Decode Payload
            payload_str = request.payload.decode('utf-8')
            data = json.loads(payload_str)

            print(data)
            print( "\n" + "="*40)

            # send data to Weather Service MS
            send_to_ms('data', data)
            
            
            # 4. Success Response
            return aiocoap.Message(code=aiocoap.CHANGED, payload=b"Data saved")
            
        except json.JSONDecodeError:
            print("❌ Error: Received non-JSON payload")
            return aiocoap.Message(code=aiocoap.BAD_REQUEST, payload=b"Invalid JSON")
        except Exception as e:
            print(f"❌ Server Error: {e}")
            return aiocoap.Message(code=aiocoap.INTERNAL_SERVER_ERROR)
        


if __name__ == "__main__":
    time.sleep(1)
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nServer stopped.")

