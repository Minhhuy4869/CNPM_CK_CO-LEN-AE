import os
import cv2
import numpy as np
from paddleocr import TextRecognition


class OcrBienSo:
    def __init__(self, duong_dan_model, duong_dan_bang_ky_tu=None, config_path=None):
        self.duong_dan_model = duong_dan_model
        self.duong_dan_bang_ky_tu = duong_dan_bang_ky_tu
        self.config_path = config_path
        self.bo_nhan_dien = None
        self._nap_mo_hinh()

    def _nap_mo_hinh(self):
        # Nếu đã có thư mục model đã fine-tune/export thì nạp từ đó; nếu chưa có thì dùng model gốc
        if self.duong_dan_model and os.path.isdir(self.duong_dan_model):
            self.bo_nhan_dien = TextRecognition(
                model_name="PP-OCRv4_mobile_rec",
                model_dir=self.duong_dan_model,
            )
        else:
            self.bo_nhan_dien = TextRecognition(model_name="PP-OCRv4_mobile_rec")

    def _chuan_bi_anh_ocr(self, anh_bien_so):
        if anh_bien_so is None:
            return None
        if not isinstance(anh_bien_so, np.ndarray):
            return None
        if anh_bien_so.size == 0:
            return None

        if len(anh_bien_so.shape) == 2:
            anh_bgr = cv2.cvtColor(anh_bien_so, cv2.COLOR_GRAY2BGR)
        elif anh_bien_so.shape[2] == 4:
            anh_bgr = cv2.cvtColor(anh_bien_so, cv2.COLOR_BGRA2BGR)
        else:
            anh_bgr = anh_bien_so

        chieu_cao, chieu_rong = anh_bgr.shape[:2]
        if chieu_rong > 0 and chieu_rong < 220:
            ty_le = 220.0 / chieu_rong
            rong_moi = int(round(chieu_rong * ty_le))
            cao_moi = int(round(chieu_cao * ty_le))
            anh_bgr = cv2.resize(anh_bgr, (rong_moi, cao_moi), interpolation=cv2.INTER_CUBIC)

        return anh_bgr

    def doc_ky_tu(self, anh_bien_so):
        """Trả về (chuoi_tho, do_tin_cay)."""
        anh_sach = self._chuan_bi_anh_ocr(anh_bien_so)
        if anh_sach is None or self.bo_nhan_dien is None:
            return "", 0.0

        ket_qua = list(self.bo_nhan_dien.predict(anh_sach, batch_size=1))
        if not ket_qua:
            return "", 0.0

        dong_ket_qua = ket_qua[0]
        if isinstance(dong_ket_qua, dict):
            du_lieu = dong_ket_qua
        else:
            du_lieu = getattr(dong_ket_qua, "res", dong_ket_qua)

        if isinstance(du_lieu, dict):
            chuoi_tho = str(du_lieu.get("rec_text", "")).strip()
            do_tin_cay = float(du_lieu.get("rec_score", 0.0))
        else:
            chuoi_tho = str(getattr(du_lieu, "rec_text", "")).strip()
            do_tin_cay = float(getattr(du_lieu, "rec_score", 0.0))

        if do_tin_cay < 0.0:
            do_tin_cay = 0.0
        if do_tin_cay > 1.0:
            do_tin_cay = 1.0

        return chuoi_tho, round(do_tin_cay, 4)
