import os


class CauHinh:
    SECRET_KEY = os.environ.get("SECRET_KEY") or "dev-secret-change-in-production-quan-ly-bai-xe"

    DB_HOST = os.environ.get("DB_HOST", "localhost")
    DB_PORT = int(os.environ.get("DB_PORT", 5432))
    DB_NAME = os.environ.get("DB_NAME", "quan_ly_bai_xe")
    DB_USER = os.environ.get("DB_USER", "postgres")
    DB_PASSWORD = os.environ.get("DB_PASSWORD", "123456")

    THU_MUC_ANH_QUET = os.environ.get("THU_MUC_ANH_QUET", "giao_dien/static/anh_bien_so")

    DUONG_DAN_WEIGHT_DETECTOR = "models/detector/license-plate-finetune-v1m.pt"
    DUONG_DAN_WEIGHT_OCR = "models/ocr/trocr_vn"
    NGUONG_TIN_CAY = 0.5

    OCR_TRAIN_TXT = "ocr_data/labels/train.txt"
    OCR_VAL_TXT = "ocr_data/labels/val.txt"
    OCR_IMG_ROOT = "ocr_data"
    OCR_LOG_DIR = "outputs/ocr_eval_trocr"

    TROCR_MODEL_ID = "microsoft/trocr-small-printed"
    OCR_MAX_TEXT_LENGTH = 16
    OCR_EPOCHS = 5
    OCR_BATCH_SIZE = 16
    OCR_LR = 5e-5

    GIO_DON_CUOI_NGAY = "23:59"
    PHI_PHAT_SINH_QUA_NGAY = {
        "O_TO": 30000.0,
        "XE_MAY": 5000.0,
        "XE_DIEN": 3000.0,
    }


cau_hinh = CauHinh()
