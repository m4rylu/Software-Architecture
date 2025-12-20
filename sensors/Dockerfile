# Base image leggera con Python
FROM python:3.9-slim
WORKDIR /sensors
# Installazione dipendenze per CoAP e
RUN pip install aiocoap linkheader
RUN pip install python-dotenv
# Copia lo script del sensore
COPY weather_sensor/weather_sensor.py .
# Esegue il sensore
CMD ["python", "./weather_sensor.py"]