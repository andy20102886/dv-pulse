FROM python:3.12-alpine

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=3000

WORKDIR /app
COPY app.py /app/app.py
RUN adduser -D -H -u 10001 appuser
USER appuser

EXPOSE 3000
CMD ["python", "-u", "/app/app.py"]
