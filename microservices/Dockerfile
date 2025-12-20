FROM python:3.9-slim
# Dipendenze per consumare e produrre messaggi Kafka
RUN pip install kafka-python
WORKDIR /weather_service
COPY . .
CMD ["python", "ms-weather_service.py"]
# Lo script viene definito nel docker-compose (es. traffic_service.py)