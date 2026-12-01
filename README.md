# ShopLite

API ร้านค้าเล็ก ๆ (Flask) ที่ทีม Dev ส่งมาให้ทีม Ops ดูแล

## รันบนเครื่อง (แบบ dev)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
pytest -q
python app.py            # http://localhost:8000/api/products
```

## รันแบบ production

```bash
gunicorn --bind 0.0.0.0:8000 --workers 2 app:app
```

ดูรายการ environment variables ทั้งหมดได้ที่ docstring ด้านบนของ `app.py`
