FROM python:3.12-slim

ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
    poppler-utils \
    && pip install --no-cache-dir pymupdf4llm \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
EXPOSE 3004
CMD ["python3", "/app/memory_studio.py"]
