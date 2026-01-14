FROM python:3.12-alpine

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt && apk add git openssh

ENTRYPOINT ["celery", "-A", "public.worker", "worker", "--loglevel=INFO"]