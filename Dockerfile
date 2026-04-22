# ----------------------
# Stage 1: Build stage
# ----------------------
FROM python:3.12-slim-bookworm AS builder

WORKDIR /app

# -----------------------------------------------
# Pass build flag so Django doesn't enforce secrets during build
# -----------------------------------------------
ARG BUILDING_DOCKER=1
ENV BUILDING_DOCKER=1

# Upgrade and install build dependencies
RUN apt-get update && apt-get -y upgrade && \
    apt-get install -y --no-install-recommends \
        build-essential \
        libpq-dev \
        curl \
        postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies into /install
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ----  GUARANTEE requests is installed in builder stage ----
RUN pip install --no-cache-dir --prefix=/install requests

# Add installed packages to PYTHONPATH so manage.py works
ENV PYTHONPATH="/install/lib/python3.12/site-packages"

# Copy application code
COPY . .

# Collect static files
RUN mkdir -p /app/static && \
    python manage.py collectstatic --noinput


# ----------------------
# Stage 2: Final runtime stage
# ----------------------
FROM python:3.12-slim-bookworm

WORKDIR /app

# ------------------------------------------------
# Runtime *does not* set BUILDING_DOCKER=1.
# Django will now enforce secrets in production.
# ------------------------------------------------
ENV BUILDING_DOCKER=0

# Security updates for runtime image
RUN apt-get update && apt-get -y upgrade && \
    apt-get install -y --no-install-recommends \
        curl \
        postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy Python packages from builder
COPY --from=builder /install /usr/local

# ----  GUARANTEE requests is available at runtime ----
RUN pip install --no-cache-dir requests

# Copy application code
COPY --from=builder /app /app

# Expose Django/Gunicorn port
EXPOSE 8000

# Start with Gunicorn (production ready)
CMD ["gunicorn", "d1.wsgi:application", "--bind", "0.0.0.0:8000", "--worker-class", "sync", "--workers", "2"]

