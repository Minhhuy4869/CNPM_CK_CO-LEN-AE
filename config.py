import os


class CauHinh:
    # Khóa session Flask
    SECRET_KEY = os.environ.get("SECRET_KEY") or "dev-secret-change-in-production-quan-ly-bai-xe"

    # Cấu hình kết nối PostgreSQL
    DB_HOST = os.environ.get("DB_HOST", "localhost")
    DB_PORT = int(os.environ.get("DB_PORT", 5432))
    DB_NAME = os.environ.get("DB_NAME", "quan_ly_bai_xe")
    DB_USER = os.environ.get("DB_USER", "postgres")
    DB_PASSWORD = os.environ.get("DB_PASSWORD", "1")

    # Thư mục lưu ảnh chụp biển số
    THU_MUC_ANH_QUET = os.environ.get("THU_MUC_ANH_QUET", "giao_dien/static/anh_bien_so")

    # Đường dẫn weight & config mô hình AI (dùng cho app)
    DUONG_DAN_WEIGHT_DETECTOR = "models/detector/license-plate-finetune-v1s.pt"
    DUONG_DAN_WEIGHT_OCR = "models/ocr/fast_plate_vn.keras"
    DUONG_DAN_CONFIG_OCR = "models/ocr/plate_config.yaml"
    NGUONG_TIN_CAY = 0.5

    # Cấu hình train / fine-tune fast-plate-ocr (sửa tại đây là đồng bộ cho train & eval)
    OCR_TRAIN_TXT = "labels/train.txt"
    OCR_VAL_TXT = "labels/val.txt"
    OCR_IMG_ROOT = "."
    OCR_DATA_DIR = "outputs/fast_plate_data"
    OCR_SAVE_DIR = "models/ocr"
    OCR_LOG_DIR = "outputs/ocr_eval"
    OCR_MODEL = "cct-xs-v1-global-model"
    OCR_WEIGHTS_GOC = ""          # Để trống nếu train mới, hoặc điền đường dẫn .keras để fine-tune
    OCR_PLATE_CONFIG_GOC = ""     # Để trống để tự sinh, hoặc điền đường dẫn .yaml khớp weight gốc
    OCR_EPOCHS = 80
    OCR_BATCH_SIZE = 64
    OCR_LR = 0.001
    OCR_IMG_HEIGHT = 64
    OCR_IMG_WIDTH = 128
    OCR_SEED = 42

    # Dọn dữ liệu cuối ngày & phí phát sinh qua ngày theo loại xe
    GIO_DON_CUOI_NGAY = "23:59"
    PHI_PHAT_SINH_QUA_NGAY = {
        "O_TO": 30000.0,
        "XE_MAY": 5000.0,
        "XE_DIEN": 3000.0,
    }


cau_hinh = CauHinh()
