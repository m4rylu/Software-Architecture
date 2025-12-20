FROM python:3.9-slim
# Serve aiocoap per ricevere/mandare CoAP e confluent-kafka per mandare a Kafka
RUN pip install aiocoap linkheader confluent-kafka
COPY . .
CMD ["python", "edge_logic.py"]