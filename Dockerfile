FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# Системные зависимости для PostgreSQL и сборки
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        curl \
        build-essential \
        libpq-dev \
        postgresql-client \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# 1. Копируем файл зависимостей (для кэширования слоя Docker)
COPY requirements.txt .

# 2. Устанавливаем зависимости через pip
RUN pip install --upgrade pip \
    && pip install -r requirements.txt

# 3. Копируем весь код проекта
COPY . .

# Создаём необходимые директории
RUN mkdir -p /app/media /app/static /app/staticfiles

EXPOSE 8000

# Копируем и делаем исполняемым entrypoint
COPY entrypoint.sh /entrypoint.sh
RUN sed -i 's/\r$//' /entrypoint.sh && chmod +x /entrypoint.sh

ENTRYPOINT ["/entrypoint.sh"]
