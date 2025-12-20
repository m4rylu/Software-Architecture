import asyncio
import json
import logging
import aiocoap.resource as resource
import aiocoap

# Configure Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("CoAPServer")

class WeatherDataResource(resource.Resource):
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
            
            # 2. Extract Sensor ID from the JSON packet
            s_id = data.get('sensor_id', 'Unknown')

            # 3. Display Data
            print("\n" + "="*40)
            print(f"📡 RECEIVED FROM: {s_id}") # ID comes from JSON now
            print(f"   🕒 Time:  {data.get('timestamp')}")
            print(f"   🌡️  Temp:  {data.get('temperature')} °C")
            print(f"   💧 Hum:   {data.get('humidity')} %")
            print(f"   🌧️  Rain:  {data.get('rain_intensity')} mm")
            print(f"   💨 Wind:  {data.get('wind')} km/h")
            print("="*40 + "\n")

            # 4. Success Response
            return aiocoap.Message(code=aiocoap.CHANGED, payload=b"Data saved")
            
        except json.JSONDecodeError:
            print("❌ Error: Received non-JSON payload")
            return aiocoap.Message(code=aiocoap.BAD_REQUEST, payload=b"Invalid JSON")
        except Exception as e:
            print(f"❌ Server Error: {e}")
            return aiocoap.Message(code=aiocoap.INTERNAL_SERVER_ERROR)

async def main():
    root = resource.Site()
    
    # Simple, static registration. No dynamic paths to fail.
    root.add_resource(['data'], WeatherDataResource())

    print("✅ CoAP Server Started on Port 5683")
    print("   Listening for data")

    # Bind to IPv4 specifically to match typical localhost behavior
    await aiocoap.Context.create_server_context(root, bind=('0.0.0.0', 5683))
    
    await asyncio.get_running_loop().create_future()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nServer stopped.")