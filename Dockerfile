FROM python:3.12-slim AS builder
WORKDIR /build
COPY requirements.txt .
RUN pip wheel --no-cache-dir --wheel-dir /wheels-shoplite -r requirements.txt

FROM python:3.12-slim
ARG APP_VERSION=dev
ENV APP_VERSION=${APP_VERSION} \
	PYTHONDONTWRITEBYTECODE=1 \
	PYTHONUNBUFFERED=1
LABEL org.opencontainers.image.source="https://github.com/phattharathon-ph/shoplite"

RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin app
WORKDIR /app
COPY --from=builder /wheels-shoplite /wheels-shoplite
RUN pip install --no-cache-dir --no-index /wheels-shoplite/* && rm -rf /wheels-shoplite
COPY --chown=10001:10001 . .

USER 10001
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=3s --retries=3 \
	CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=2)"
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "app:app"]

