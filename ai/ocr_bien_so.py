import inspect
import logging
import os
import cv2
import numpy as np

logger = logging.getLogger(__name__)


class OcrBienSo:
    def __init__(self, duong_dan_model, duong_dan_bang_ky_tu=None, config_path=None):
        self.duong_dan_model = duong_dan_model
        self.duong_dan_bang_ky_tu = duong_dan_bang_ky_tu
        self.config_path = config_path
        self.bo_nhan_dien = None
        self.pad_char = "_"
        self._nap_mo_hinh()

    def _nap_mo_hinh(self):
        if not self.duong_dan_model or not os.path.exists(self.duong_dan_model):
            logger.warning("Không tìm thấy weight OCR: %s", self.duong_dan_model)
            return

        try:
            from fast_plate_ocr import LicensePlateRecognizer

            params = set(inspect.signature(LicensePlateRecognizer.__init__).parameters.keys())
            kwargs = {}

            for ten_tham_so in ("weights", "model_path", "keras_model_path", "onnx_model_path", "model"):
                if ten_tham_so in params:
                    kwargs[ten_tham_so] = self.duong_dan_model
                    break

            if self.config_path and os.path.isfile(self.config_path):
                for ten_cfg in ("plate_config_file", "config_file", "config_path", "plate_config"):
                    if ten_cfg in params:
                        kwargs[ten_cfg] = self.config_path
                        break

            if kwargs:
                self.bo_nhan_dien = LicensePlateRecognizer(**kwargs)
            else:
                self.bo_nhan_dien = LicensePlateRecognizer(self.duong_dan_model)

            config = getattr(self.bo_nhan_dien, "config", None)
            if config is not None:
                self.pad_char = getattr(config, "pad_char", "_")
        except Exception:
            logger.exception(
                "Lỗi khởi tạo fast-plate-ocr với weights=%s, config=%s",
                self.duong_dan_model,
                self.config_path,
            )
            self.bo_nhan_dien = None

    def _chuan_bi_anh_ocr(self, anh_bien_so):
        if anh_bien_so is None or not isinstance(anh_bien_so, np.ndarray) or anh_bien_so.size == 0:
            return None

        if anh_bien_so.ndim == 2:
            anh_bgr = cv2.cvtColor(anh_bien_so, cv2.COLOR_GRAY2BGR)
        elif anh_bien_so.shape[2] == 4:
            anh_bgr = cv2.cvtColor(anh_bien_so, cv2.COLOR_BGRA2BGR)
        else:
            anh_bgr = anh_bien_so

        chieu_cao, chieu_rong = anh_bgr.shape[:2]
        if chieu_rong > 0 and chieu_rong < 220:
            ty_le = 220.0 / chieu_rong
            anh_bgr = cv2.resize(
                anh_bgr,
                (int(round(chieu_rong * ty_le)), int(round(chieu_cao * ty_le))),
                interpolation=cv2.INTER_CUBIC,
            )
        return anh_bgr

    def _tach_ket_qua_run(self, ket_qua):
        if ket_qua is None:
            return [], None
        if isinstance(ket_qua, tuple) and len(ket_qua) == 2:
            return ket_qua[0], ket_qua[1]
        return ket_qua, None

    def doc_ky_tu(self, anh_bien_so):
        """Trả về (chuoi_tho, do_tin_cay)."""
        anh_sach = self._chuan_bi_anh_ocr(anh_bien_so)
        if anh_sach is None or self.bo_nhan_dien is None:
            return "", 0.0

        try:
            raw = self.bo_nhan_dien.run(anh_sach, return_confidence=True)
        except TypeError:
            raw = self.bo_nhan_dien.run(anh_sach)
        except Exception:
            logger.exception("Lỗi khi chạy OCR suy luận")
            return "", 0.0

        bien_so_list, xac_suat = self._tach_ket_qua_run(raw)
        if not bien_so_list:
            return "", 0.0

        chuoi_tho = str(bien_so_list[0]).replace(self.pad_char, "").strip()
        if not chuoi_tho:
            return "", 0.0

        do_tin_cay = 0.0
        if xac_suat is not None:
            arr = np.asarray(xac_suat, dtype=np.float32)
            if arr.ndim > 1:
                arr = arr[0]
            if arr.size >= len(chuoi_tho):
                arr = arr[: len(chuoi_tho)]
            if arr.size > 0:
                do_tin_cay = float(np.mean(arr))

        return chuoi_tho, round(max(0.0, min(1.0, do_tin_cay)), 4)