FROM python:3.12.11-slim

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

# O simulador Mosaik da rede de comunicacao: entra no laco do Mosaik da
# co-simulacao e consulta o OMNeT++ (conteiner omnet) por ZeroMQ.
COPY omnet_consulta.py .

EXPOSE 5674/tcp

CMD ["python", "-u", "omnet_consulta.py", "--remote", "0.0.0.0:5674"]
