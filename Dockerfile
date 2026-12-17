# Uygulama (MiniMarket) ve VisionGuard aynı imajı kullanır.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app
COPY . .
# Düzenlenebilir kurulum: paket her zaman /app altındaki kodu ve klasörleri kullanır.
RUN pip install -e ".[dev]"

EXPOSE 5000
CMD ["flask", "--app", "demo_app.app", "run", "--host", "0.0.0.0", "--port", "5000"]
