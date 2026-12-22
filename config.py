import os
import secrets


class CauHinh:
    # Khoa session Flask
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_urlsafe(32)

    # Cấu hình kết nối PostgreSQL
    DB_HOST = os.environ.get("DB_HOST", "localhost")
    DB_PORT = int(os.environ.get("DB_PORT", 5432))
    DB_NAME = os.environ.get("DB_NAME", "quan_ly_bai_xe")
    DB_USER = os.environ.get("DB_USER", "postgres")
    DB_PASSWORD = os.environ.get("DB_PASSWORD", "1")

    # Thư mục lưu ảnh chụp biển số
    THU_MUC_ANH_QUET = os.environ.get("THU_MUC_ANH_QUET", "giao_dien/static/anh_bien_so")

    # Đường dẫn weight mô hình AI (dùng mô hình có sẵn)
    DUONG_DAN_WEIGHT_DETECTOR = os.environ.get(
        "DUONG_DAN_WEIGHT_DETECTOR", "models/detector/license-plate-finetune-v1s.pt"
    )
    DUONG_DAN_WEIGHT_OCR = os.environ.get(
        "DUONG_DAN_WEIGHT_OCR", "models/ocr/best_crnn.pt"
    )
    NGUONG_TIN_CAY = float(os.environ.get("NGUONG_TIN_CAY", 0.5))

    # Dọn dữ liệu cuối ngày & phí phát sinh qua ngày theo loại xe
    GIO_DON_CUOI_NGAY = os.environ.get("GIO_DON_CUOI_NGAY", "23:59")
    PHI_PHAT_SINH_QUA_NGAY = {
        "O_TO": 30000.0,
        "XE_MAY": 5000.0,
        "XE_DIEN": 3000.0,
    }


cau_hinh = CauHinh()
