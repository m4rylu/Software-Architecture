# Usa una versione leggera di Python
FROM python:3.10-slim

# Crea una cartella per il nostro server dentro Docker
WORKDIR /edge_receiver

# Installa la libreria CoAP
RUN pip install aiocoap

# Copia il nostro file server.py dentro Docker
COPY edge-receiver.py .

# Apri la porta 5683 (importante: CoAP usa UDP, non TCP!)
EXPOSE 5683/udp

# Fai partire il server quando si accende il container
CMD ["python", "edge-receiver.py"]