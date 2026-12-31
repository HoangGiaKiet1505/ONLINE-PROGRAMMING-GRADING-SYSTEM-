
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV TMPDIR=/tmp

# Install C++ compiler
RUN apt-get update && apt-get install -y --no-install-recommends \
    g++ \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Create non-root user
RUN useradd --system --uid 10001 --create-home sandboxuser \
    && mkdir -p /tmp/oj-work \
    && chown -R sandboxuser:sandboxuser /app /tmp/oj-work

COPY runner.py limits.py ./

RUN chown sandboxuser:sandboxuser /app/runner.py /app/limits.py

USER 10001

ENTRYPOINT ["python", "-B", "/app/runner.py"]
