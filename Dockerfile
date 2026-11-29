FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY server.py media_pipeline.py ./
COPY static/ ./static/

RUN mkdir -p /app/recordings /app/certs
ENV MEETINGS_HOST=0.0.0.0
ENV MEETINGS_HTTP_PORT=8765

EXPOSE 8765 8766
CMD ["python", "-X", "utf8", "server.py"]
