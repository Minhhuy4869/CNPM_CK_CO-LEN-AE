import os

# Tắt oneDNN / MKL-DNN trên Windows CPU để tránh lỗi NotImplementedError của PaddlePaddle mới
os.environ.setdefault("FLAGS_use_mkldnn", "0")
os.environ.setdefault("FLAGS_enable_pir_api", "0")

import cv2


class OcrBienSo:
    def __init__(self, duong_dan_model, duong_dan_bang_ky_tu=None):
        self.duong_dan_model = duong_dan_model
        self.duong_dan_bang_ky_tu = duong_dan_bang_ky_tu
        self.mo_hinh = None
        self.loai_mo_hinh = None
        self._nap_mo_hinh()

    def _nap_mo_hinh(self):
        # 1. Nạp trọng số .pt có sẵn bằng Ultralytics YOLO
        if self.duong_dan_model and os.path.isfile(self.duong_dan_model):
            try:
                from ultralytics import YOLO
                self.mo_hinh = YOLO(self.duong_dan_model)
                self.loai_mo_hinh = "yolo"
                return
            except Exception:
                self.mo_hinh = None

        # 2. Dự phòng dùng PaddleOCR (tắt MKL-DNN/oneDNN và các bộ tiền xử lý nặng không cần thiết)
        try:
            from paddleocr import PaddleOCR
            try:
                self.mo_hinh = PaddleOCR(
                    lang="en",
                    enable_mkldnn=False,
                    use_doc_orientation_classify=False,
                    use_doc_unwarping=False,
                    use_textline_orientation=False,
                )
            except TypeError:
                self.mo_hinh = PaddleOCR(lang="en", enable_mkldnn=False)
            self.loai_mo_hinh = "paddle"
        except Exception:
            self.mo_hinh = None
            self.loai_mo_hinh = None

    def _chuan_bi_anh_ocr(self, anh_bien_so):
        if anh_bien_so is None:
            return None
        if len(anh_bien_so.shape) == 2:
            anh_bgr = cv2.cvtColor(anh_bien_so, cv2.COLOR_GRAY2BGR)
        else:
            anh_bgr = anh_bien_so

        # Phóng to nhẹ nếu ảnh biển số cắt ra quá nhỏ để OCR dễ đọc
        chieu_cao, chieu_rong = anh_bgr.shape[:2]
        if chieu_rong > 0 and chieu_rong < 220:
            ty_le = 220.0 / chieu_rong
            anh_bgr = cv2.resize(
                anh_bgr,
                (int(chieu_rong * ty_le), int(chieu_cao * ty_le)),
                interpolation=cv2.INTER_CUBIC,
            )
        return anh_bgr

    def _doc_bang_yolo(self, anh_bgr):
        ket_qua = self.mo_hinh(anh_bgr, verbose=False)
        cac_ky_tu = []

        for dong in ket_qua:
            if dong.boxes is None or dong.boxes.xyxy is None:
                continue
            ten_lop = dong.names or getattr(self.mo_hinh, "names", {}) or {}
            boxes = dong.boxes.xyxy.tolist()
            confs = dong.boxes.conf.tolist() if dong.boxes.conf is not None else [0.0] * len(boxes)
            classes = dong.boxes.cls.tolist() if dong.boxes.cls is not None else [0] * len(boxes)

            for hop, conf, cls_id in zip(boxes, confs, classes):
                x1, y1, x2, y2 = hop[:4]
                nhan = str(ten_lop.get(int(cls_id), "")).strip()
                if nhan:
                    cac_ky_tu.append({
                        "cx": (x1 + x2) / 2.0,
                        "cy": (y1 + y2) / 2.0,
                        "h": max(1.0, y2 - y1),
                        "ky_tu": nhan,
                        "conf": float(conf),
                    })

        if not cac_ky_tu:
            return "", 0.0

        chieu_cao_tb = sum(item["h"] for item in cac_ky_tu) / len(cac_ky_tu)
        cac_ky_tu.sort(key=lambda item: (int(item["cy"] // max(10.0, chieu_cao_tb * 0.6)), item["cx"]))

        chuoi_tho = "".join(item["ky_tu"] for item in cac_ky_tu)
        do_tin_cay = sum(item["conf"] for item in cac_ky_tu) / len(cac_ky_tu)
        return chuoi_tho, round(float(do_tin_cay), 4)

    def _doc_bang_paddle(self, anh_bgr):
        anh_rgb = cv2.cvtColor(anh_bgr, cv2.COLOR_BGR2RGB)
        try:
            ket_qua = self.mo_hinh.ocr(anh_rgb)
        except Exception:
            return "", 0.0

        chuoi_gop = []
        diem_gop = []

        for trang in ket_qua or []:
            if not trang:
                continue
            if isinstance(trang, dict):
                texts = trang.get("rec_texts") or []
                scores = trang.get("rec_scores") or []
                for idx, txt in enumerate(texts):
                    if txt:
                        chuoi_gop.append(str(txt))
                        diem_gop.append(float(scores[idx]) if idx < len(scores) else 0.0)
                continue

            for dong in trang:
                if isinstance(dong, (list, tuple)) and len(dong) >= 2 and isinstance(dong[1], (list, tuple)):
                    chuoi_gop.append(str(dong[1][0]))
                    diem_gop.append(float(dong[1][1]))

        chuoi_tho = " ".join(chuoi_gop).strip()
        do_tin_cay = sum(diem_gop) / len(diem_gop) if diem_gop else 0.0
        return chuoi_tho, round(float(do_tin_cay), 4)

    def doc_ky_tu(self, anh_bien_so):
        """Trả về (chuoi_tho, do_tin_cay)."""
        anh_sach = self._chuan_bi_anh_ocr(anh_bien_so)
        if anh_sach is None or self.mo_hinh is None:
            return "", 0.0

        if self.loai_mo_hinh == "yolo":
            return self._doc_bang_yolo(anh_sach)

        if self.loai_mo_hinh == "paddle":
            return self._doc_bang_paddle(anh_sach)

        return "", 0.0