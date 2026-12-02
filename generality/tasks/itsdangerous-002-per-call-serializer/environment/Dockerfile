FROM python:3.12-slim
WORKDIR /app
# Base repository (pallets/itsdangerous) is mounted/copied at build time by the
# task consumer; install it plus the test runner.
COPY itsdangerous-src/ /app/itsdangerous-src/
RUN apt-get update && apt-get install -y --no-install-recommends git patch && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir pytest && pip install --no-cache-dir -e /app/itsdangerous-src
