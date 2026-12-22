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

    # 1 đường dẫn A duy nhất cho mô hình OCR (app, eval, train, export đều dùng)
    DUONG_DAN_WEIGHT_DETECTOR = "models/detector/license-plate-finetune-v1s.pt"
    DUONG_DAN_WEIGHT_OCR = "models/ocr/paddle_rec_vn"
    NGUONG_TIN_CAY = 0.5

    # Dữ liệu & tham số fine-tune PaddleOCR rec
    OCR_TRAIN_TXT = "ocr_data/labels/train.txt"
    OCR_VAL_TXT = "ocr_data/labels/val.txt"
    OCR_IMG_ROOT = "ocr_data"
    OCR_DATA_DIR = "outputs/paddle_ocr_data"
    OCR_LOG_DIR = "outputs/ocr_eval"

    OCR_MODEL_NAME = "PP-OCRv4_mobile_rec"
    OCR_REPO_DIR = "PaddleOCR"
    OCR_TRAIN_CONFIG = "PaddleOCR/configs/rec/PP-OCRv4/ch_PP-OCRv4_rec.yml"
    OCR_PRETRAINED_MODEL = "models/ocr/pretrained/best_accuracy"
    OCR_USE_SPACE_CHAR = False
    OCR_MAX_TEXT_LENGTH = 12
    OCR_EPOCHS = 30
    OCR_BATCH_SIZE = 32
    OCR_LR = 0.0005

    # Dọn dữ liệu cuối ngày & phí phát sinh qua ngày theo loại xe
    GIO_DON_CUOI_NGAY = "23:59"
    PHI_PHAT_SINH_QUA_NGAY = {
        "O_TO": 30000.0,
        "XE_MAY": 5000.0,
        "XE_DIEN": 3000.0,
    }


cau_hinh = CauHinh()
