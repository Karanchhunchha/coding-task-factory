FROM python:3.12-slim
WORKDIR /app
# Base repository (pallets/click) is mounted/copied at build time by the
# task consumer; install it plus the test runner.
COPY click-src/ /app/click-src/
RUN pip install --no-cache-dir pytest && pip install --no-cache-dir -e /app/click-src
