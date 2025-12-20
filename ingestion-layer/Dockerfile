FROM python:3.9-slim
# Serve aiocoap per ricevere/mandare CoAP e confluent-kafka per mandare a Kafka
RUN pip install aiocoap
RUN pip install kafka-python
WORKDIR /ingestion_layer

COPY . .
CMD ["python", "ingestion-layer.py"]