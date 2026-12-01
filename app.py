"""ShopLite: เว็บ API ร้านค้าเล็ก ๆ ที่ใช้เป็น "แอปของบริษัท" ตลอดทั้ง Lab

Endpoints
  GET  /healthz            liveness (แอปยังมีชีวิตไหม)
  GET  /readyz             readiness (ต่อฐานข้อมูลได้ไหม)
  GET  /version            เวอร์ชันของแอป
  GET  /metrics            Prometheus metrics
  GET  /api/products       รายการสินค้า
  GET  /api/products/<id>  สินค้าชิ้นเดียว
  POST /api/products       เพิ่มสินค้า {"name": str, "price": number}

Config ผ่าน environment variables
  DATABASE_URL   postgresql://user:pass@host:5432/db  (ไม่ตั้ง = ใช้ SQLite ในไฟล์)
  SQLITE_PATH    path ของไฟล์ SQLite (ค่าเริ่มต้น /tmp/shoplite.db)
  APP_VERSION    เวอร์ชันที่จะแสดงใน /version
  LOG_FORMAT     text | json
  LOG_LEVEL      DEBUG | INFO | WARNING | ERROR
"""

import json
import logging
import os
import sys
import time

from flask import Flask, g, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

import db

APP_VERSION = os.getenv("APP_VERSION", "0.1.0")

REQUESTS = Counter("http_requests_total", "Total HTTP requests", ["method", "endpoint", "status"])
LATENCY = Histogram("http_request_duration_seconds", "HTTP request latency", ["method", "endpoint"])


class JsonFormatter(logging.Formatter):
    def format(self, record):
        payload = {
            "ts": self.formatTime(record, "%Y-%m-%dT%H:%M:%S%z"),
            "level": record.levelname.lower(),
            "logger": record.name,
            "msg": record.getMessage(),
        }
        for key in ("method", "path", "status", "duration_ms", "remote_addr"):
            if hasattr(record, key):
                payload[key] = getattr(record, key)
        if record.exc_info:
            payload["exc"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)


def setup_logging():
    handler = logging.StreamHandler(sys.stdout)
    if os.getenv("LOG_FORMAT", "text") == "json":
        handler.setFormatter(JsonFormatter())
    else:
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(os.getenv("LOG_LEVEL", "INFO").upper())
    logging.getLogger("werkzeug").setLevel(logging.WARNING)


setup_logging()
log = logging.getLogger("shoplite")


def create_app():
    app = Flask(__name__)
    db.init()

    @app.before_request
    def _start_timer():
        g.start = time.perf_counter()

    @app.after_request
    def _record(response):
        endpoint = request.url_rule.rule if request.url_rule else "unmatched"
        elapsed = time.perf_counter() - g.get("start", time.perf_counter())
        if endpoint != "/metrics":
            REQUESTS.labels(request.method, endpoint, response.status_code).inc()
            LATENCY.labels(request.method, endpoint).observe(elapsed)
            level = logging.WARNING if response.status_code >= 400 else logging.INFO
            log.log(
                level,
                "%s %s %s",
                request.method,
                request.path,
                response.status_code,
                extra={
                    "method": request.method,
                    "path": request.path,
                    "status": response.status_code,
                    "duration_ms": round(elapsed * 1000, 2),
                    "remote_addr": request.headers.get("X-Forwarded-For", request.remote_addr),
                },
            )
        response.headers["X-App-Version"] = APP_VERSION
        return response

    @app.errorhandler(Exception)
    def _unhandled(exc):
        code = getattr(exc, "code", 500)
        if code >= 500:
            log.exception("unhandled error")
        return jsonify(error=str(exc) if code < 500 else "internal error"), code

    @app.get("/healthz")
    def healthz():
        return jsonify(status="ok")

    @app.get("/readyz")
    def readyz():
        try:
            db.ping()
        except Exception as exc:  # noqa: BLE001
            log.error("database not ready: %s", exc)
            return jsonify(status="not ready", reason="database"), 503
        return jsonify(status="ready", backend=db.backend())

    @app.get("/version")
    def version():
        return jsonify(version=APP_VERSION)

    @app.get("/metrics")
    def metrics():
        return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}

    @app.get("/api/products")
    def list_products():
        return jsonify(db.list_products())

    @app.get("/api/products/<int:product_id>")
    def get_product(product_id):
        product = db.get_product(product_id)
        if product is None:
            return jsonify(error="not found"), 404
        return jsonify(product)

    @app.post("/api/products")
    def create_product():
        data = request.get_json(silent=True) or {}
        name = data.get("name")
        price = data.get("price")
        if not isinstance(name, str) or not name.strip():
            return jsonify(error="name is required"), 400
        if not isinstance(price, (int, float)) or price < 0:
            return jsonify(error="price must be a non-negative number"), 400
        return jsonify(db.create_product(name.strip(), float(price))), 201

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8000")))
