import os
import random
from datetime import datetime
from aiocoap import Context, Message, PUT
from dotenv import load_dotenv

load_dotenv()

# Configurazione (nel .env userai COAP_SERVER_IP invece di BROKER)
SENSOR_ID = os.getenv("SENSOR_ID")
COAP_SERVER_URI = f"coap://{os.getenv('COAP_SERVER_IP')}/humidity/{SENSOR_ID}"
SENSORS_PUBLISH_DELAY = int(os.getenv("SENSORS_PUBLISH_DELAY", 5))

def get_humidity(hour):
    if 0 <= hour < 6:
        # Notte fonda: umidità alta tra 80 e 90
        valore = random.uniform(80, 90)
    elif 6 <= hour < 12:
        # Mattina: scende gradualmente verso i 60
        valore = random.uniform(60, 80)
    elif 12 <= hour < 18:
        # Pomeriggio: il sole scalda, umidità bassa (40-60)
        valore = random.uniform(40, 60)
    else:
        # Sera: il sole cala, l'umidità risale (60-80)
        valore = random.uniform(60, 80)

    return valore

def get_temperature(month, hour):
    """Genera una temperatura realistica basata su mese e ora."""

    # --- 1. DECIDIAMO LA BASE IN BASE AL MESE ---
    if month in [12, 1, 2]:  # Dicembre, Gennaio, Febbraio (Inverno)
        temp_base = random.uniform(0, 8)
    elif month in [6, 7, 8]:  # Giugno, Luglio, Agosto (Estate)
        temp_base = random.uniform(25, 33)
    elif month in [3, 4, 5]:  # Primavera
         temp_base = random.uniform(12, 20)
    else:  # Autunno
         temp_base = random.uniform(10, 18)

        # --- 2. AGGIUSTIAMO IN BASE ALL'ORA (Il ciclo del sole) ---
    if 12 <= hour <= 16:
        # Se è pomeriggio, aggiungiamo da 3 a 6 gradi (fa più caldo!)
        temp_base += random.uniform(3, 6)
    elif 0 <= hour <= 5:
        # Se è notte fonda, togliamo da 2 a 5 gradi (fa freddo)
        temp_base -= random.uniform(2, 5)

    # Restituiamo il valore finale arrotondato a 1 numero dopo la virgola
    return round(temp_base, 1)

def send_coap_data():
    protocol = Context.create_client_context()

    while True:
        now=datetime.now()
        humidity = get_humidity(now.hour)
        temperature = get_temperature(now.month, now.year)
        print("humidity", humidity)
        print("temperature", temperature)


send_coap_data()

