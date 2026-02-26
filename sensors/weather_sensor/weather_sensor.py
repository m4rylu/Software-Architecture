import asyncio
import os
import json
import random
import time
from datetime import datetime
from aiocoap import Context, Message, PUT
from dotenv import load_dotenv

load_dotenv()

# --- CONFIGURAZIONE ---
SENSOR_ID = "SENSOR_0" # verrà aggiunta una cifra da 1 a 4 tramite random
COAP_SERVER_IP = os.getenv("COAP_SERVER_IP", "edge-receiver")
COAP_SERVER_URI = f"coap://{COAP_SERVER_IP}/data"
# SENSORS_PUBLISH_DELAY = int(os.getenv("SENSORS_PUBLISH_DELAY", 5))

current_rain_intensity=0.0


# --- FUNZIONE TEMPERATURA ---
def get_temperature(month, hour):
    if month in [12, 1, 2]:
        temp_base = 5
    elif month in [6, 7, 8]:
        temp_base = 28
    else:
        temp_base = 18

    # Calore del sole tra le 12 e le 16
    if 12 <= hour <= 16:
        temp_base += 5
    # Freddo della notte tra le 0 e le 5
    elif 0 <= hour <= 6:
        temp_base -= 5

    return round(temp_base + random.uniform(-2, 2), 1)


# --- FUNZIONE UMIDITÀ ---
def get_humidity(hour):
    # Di notte l'umidità sale, di giorno col sole scende
    if 0 <= hour < 6:
        return round(random.uniform(80, 95), 1)
    elif 12 <= hour < 18:
        return round(random.uniform(40, 60), 1)
    else:
        return round(random.uniform(60, 80), 1)

def get_rain():
    global current_rain_intensity

    chance = random.random()

    if current_rain_intensity == 0:
        if chance < 0.05:
            current_rain_intensity = random.uniform(0.5, 2.0)
    else:
        if chance < 0.70:
            variazione = random.uniform(-1.0, 1.5)
            current_rain_intensity += variazione
        elif chance > 0.95:
            current_rain_intensity = 0.0

    current_rain_intensity = max(0.0, min(50.0, current_rain_intensity))
    return round(current_rain_intensity, 1)


def get_wind(rain_intensity):
    # Base di vento che c'è sempre (tra 5 e 15 km/h)
    base_wind = random.uniform(5, 15)

    # Se piove, aggiungiamo velocità proporzionale alla pioggia
    storm_factor = rain_intensity * random.uniform(5, 10)

    # Aggiungiamo una "raffica" casuale ogni tanto
    gust = random.uniform(0, 20) if random.random() > 0.8 else 0

    wind_speed = base_wind + storm_factor + gust
    return round(wind_speed, 1)

def get_pressure(rain_intensity):
    # Partiamo da una pressione media "da pioggia"
    # Se piove (rain_intensity > 0), la pressione scende sotto i 1000
    if rain_intensity > 0:
        base_pressure = 990 + random.uniform(-10, 5)
    else:
        # Se c'è il sole, pressione alta
        base_pressure = 1015 + random.uniform(-5, 10)

    return round(base_pressure, 1)


# --- INVIO DATI ---
async def send_data():
    protocol = await Context.create_client_context()
    print(f"Sensore {SENSOR_ID} avviato...")

    request_count = 0
    last_report = time.time()

    while True:
        try:
            now = datetime.now()
            # Prendiamo il mese attuale (1-12) e l'ora attuale (0-23)
            current_month = now.month
            current_hour = now.hour

            # Generiamo i dati finti ma realistici
            t = get_temperature(current_month, current_hour)
            h = get_humidity(current_hour)
            r = get_rain()
            p = get_pressure(r)
            w = get_wind(r)
            
            # Creiamo il pacchetto JSON
            payload = json.dumps({
                "sensor_id": SENSOR_ID + str(random.randint(1,4)),
                "temperature": t,
                "humidity": h,
                "rain_intensity": r,
                "wind": w,
                "pressure": p,
                "timestamp": now.strftime("%H:%M:%S")
            }).encode('utf-8')

            # print(f"Preparando invio dati al server CoAP {COAP_SERVER_URI}...")

            # Spediamo via CoAP
            request = Message(code=PUT, payload=payload, uri=COAP_SERVER_URI)
            await protocol.request(request).response

            request_count += 1
            # print(f"Inviato: Temp {t}°C, Umidità {h}%, Rain Intensity {r}/50, Wind Speed {w} Km/h, Pressure {p} hPa")

            # Report requests per minute every 60s
            now_ts = time.time()
            if now_ts - last_report >= 60:
                print(f"Requests in last minute: {request_count}")
                request_count = 0
                last_report = now_ts

            # await asyncio.sleep(1)

        except Exception as e:
            print(f"Errore: {e}")


if (__name__ == "__main__"):
    print("Avviando Weather Sensor...")
    asyncio.run(send_data())

