"""Script khởi tạo cơ sở dữ liệu PostgreSQL cho hệ thống Quản lý bãi xe Tinh Quang."""

import os
import sys
import psycopg2
from psycopg2 import sql

# Cho phép chạy trực tiếp: python du_lieu/khoi_tao_db.py
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from config import cau_hinh

SQL_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "khoi_tao_db.sql")


def dam_bao_database_ton_tai():
    ket_noi = psycopg2.connect(
        host=cau_hinh.DB_HOST,
        port=cau_hinh.DB_PORT,
        dbname="postgres",
        user=cau_hinh.DB_USER,
        password=cau_hinh.DB_PASSWORD,
    )
    ket_noi.autocommit = True
    try:
        with ket_noi.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (cau_hinh.DB_NAME,))
            if cur.fetchone() is None:
                cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(cau_hinh.DB_NAME)))
                print(f"Đã tạo database '{cau_hinh.DB_NAME}'.")
            else:
                print(f"Database '{cau_hinh.DB_NAME}' đã tồn tại.")
    finally:
        ket_noi.close()


def chay_file_sql():
    with open(SQL_FILE, "r", encoding="utf-8") as f:
        noi_dung_sql = f.read()

    ket_noi = psycopg2.connect(
        host=cau_hinh.DB_HOST,
        port=cau_hinh.DB_PORT,
        dbname=cau_hinh.DB_NAME,
        user=cau_hinh.DB_USER,
        password=cau_hinh.DB_PASSWORD,
    )
    try:
        with ket_noi.cursor() as cur:
            cur.execute(noi_dung_sql)
        ket_noi.commit()
        print("Đã tạo toàn bộ bảng và nạp dữ liệu mẫu thành công!")
    except Exception:
        ket_noi.rollback()
        raise
    finally:
        ket_noi.close()


if __name__ == "__main__":
    dam_bao_database_ton_tai()
    chay_file_sql()
