FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends libpq5 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# collectstatic n'a besoin ni de secret réel ni de connexion BDD — valeurs
# de build factices, écrasées à l'exécution par les secrets Fly.io.
RUN SECRET_KEY=build-time-only DATABASE_URL=sqlite:///build.sqlite3 \
    python manage.py collectstatic --noinput --skip-checks

EXPOSE 8000

CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "2"]
