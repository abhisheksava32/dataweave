FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir \
    pandas==2.1.4 \
    sqlalchemy==2.0.23 \
    click==8.1.7 \
    pyyaml==6.0.1 \
    requests==2.31.0 \
    jinja2==3.1.2 \
    python-dateutil==2.8.2

COPY . .

RUN pip install --no-cache-dir -e .

ENTRYPOINT ["dataweave"]
CMD ["--help"]
