FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        curl \
        build-essential \
        libpq-dev \
        postgresql-client \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

RUN pip install --upgrade pip \
    && pip install \
        "django>=5.0,<6.0" \
        "djangorestframework>=3.14.0" \
        "psycopg2-binary>=2.9.9" \
        "python-dotenv>=1.0.0" \
        "drf-polymorphic>=2.1.1,<3.0.0" \
        "drf-spectacular>=0.29.0,<0.30.0" \
        "Pillow>=10.0.0" \
        "django-storages>=1.14.6,<2.0.0" \
        "boto3>=1.43.24,<2.0.0" \
        "django-cors-headers>=4.3.0" \
        "djangorestframework-simplejwt>=5.3.0" \
        "django-unfold>=0.97.0"

COPY . .

RUN mkdir -p /app/media /app/static /app/staticfiles

EXPOSE 8000

COPY entrypoint.sh /entrypoint.sh
RUN sed -i 's/\r$//' /entrypoint.sh && chmod +x /entrypoint.sh

ENTRYPOINT ["/entrypoint.sh"]
