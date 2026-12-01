"""ชั้นฐานข้อมูลแบบเรียบง่าย: ใช้ PostgreSQL ถ้ามี DATABASE_URL ไม่งั้นใช้ SQLite"""

import os
import sqlite3

SEED = [("Mechanical Keyboard", 2490.0), ("USB-C Hub", 890.0), ("Laptop Stand", 1290.0)]


def backend():
    url = os.getenv("DATABASE_URL", "")
    return "postgres" if url.startswith(("postgres://", "postgresql://")) else "sqlite"


def _connect():
    if backend() == "postgres":
        import psycopg

        return psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=3)
    return sqlite3.connect(os.getenv("SQLITE_PATH", "/tmp/shoplite.db"))


def _ph():
    return "%s" if backend() == "postgres" else "?"


def init():
    try:
        conn = _connect()
    except Exception:  # noqa: BLE001  ฐานข้อมูลยังไม่พร้อม -> /readyz จะรายงานเอง
        return
    with conn:
        cur = conn.cursor()
        if backend() == "postgres":
            cur.execute(
                "CREATE TABLE IF NOT EXISTS products ("
                "id SERIAL PRIMARY KEY, name TEXT NOT NULL, price NUMERIC(10,2) NOT NULL)"
            )
        else:
            cur.execute(
                "CREATE TABLE IF NOT EXISTS products ("
                "id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, price REAL NOT NULL)"
            )
        cur.execute("SELECT COUNT(*) FROM products")
        if cur.fetchone()[0] == 0:
            ph = _ph()
            cur.executemany(f"INSERT INTO products (name, price) VALUES ({ph}, {ph})", SEED)
    conn.close()


def ping():
    conn = _connect()
    try:
        conn.cursor().execute("SELECT 1")
    finally:
        conn.close()
    init()


def _row(r):
    return {"id": r[0], "name": r[1], "price": float(r[2])}


def list_products():
    conn = _connect()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, name, price FROM products ORDER BY id")
        return [_row(r) for r in cur.fetchall()]
    finally:
        conn.close()


def get_product(product_id):
    conn = _connect()
    try:
        cur = conn.cursor()
        cur.execute(f"SELECT id, name, price FROM products WHERE id = {_ph()}", (product_id,))
        r = cur.fetchone()
        return _row(r) if r else None
    finally:
        conn.close()


def create_product(name, price):
    conn = _connect()
    try:
        with conn:
            cur = conn.cursor()
            ph = _ph()
            if backend() == "postgres":
                cur.execute(
                    f"INSERT INTO products (name, price) VALUES ({ph}, {ph}) RETURNING id",
                    (name, price),
                )
                new_id = cur.fetchone()[0]
            else:
                cur.execute(
                    f"INSERT INTO products (name, price) VALUES ({ph}, {ph})", (name, price)
                )
                new_id = cur.lastrowid
        return {"id": new_id, "name": name, "price": price}
    finally:
        conn.close()
