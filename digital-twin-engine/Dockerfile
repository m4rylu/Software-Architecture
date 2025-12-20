FROM python:3.9-slim

WORKDIR /digital_twin_engine

RUN pip install kafka-python
RUN pip install influxdb-client

COPY . .

CMD ["python", "digital_twin_engine.py"]
