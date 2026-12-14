import os
import cv2
import numpy as np


class OcrBienSo:
    def __init__(self, duong_dan_model, duong_dan_bang_ky_tu=None):
        self.duong_dan_model = duong_dan_model
        self.duong_dan_bang_ky_tu = duong_dan_bang_ky_tu
        self.mo_hinh = None
        self.loai_mo_hinh = None
        self._nap_mo_hinh()

    def _nap_mo_hinh(self):
        # Ưu tiên nạp model tự train / weight .pt nếu có file
        if self.duong_dan_model and os.path.exists(self.duong_dan_model):
            try:
                import torch
                self.mo_hinh = torch.load(self.duong_dan_model, map_location="cpu")
                if hasattr(self.mo_hinh, "eval"):
                    self.mo_hinh.eval()
                self.loai_mo_hinh = "torch"
                return
            except Exception:
                self.mo_hinh = None

        # Dự phòng dùng thư viện OCR có sẵn (PaddleOCR nếu đã cài)
        try:
            from paddleocr import PaddleOCR
            self.mo_hinh = PaddleOCR(use_angle_cls=True, lang="en", show_log=False)
            self.loai_mo_hinh = "paddle"
        except Exception:
            self.mo_hinh = None

    def _chuan_bi_anh_ocr(self, anh_bien_so):
        if anh_bien_so is None:
            return None
        if len(anh_bien_so.shape) == 3:
            anh_xam = cv2.cvtColor(anh_bien_so, cv2.COLOR_BGR2GRAY)
        else:
            anh_xam = anh_bien_so
        anh_phong_to = cv2.resize(anh_xam, (240, 80))
        _, anh_nhi_phan = cv2.threshold(
            anh_phong_to, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
        )
        return anh_nhi_phan

    def doc_ky_tu(self, anh_bien_so):
        """Trả về (chuoi_tho, do_tin_cay)."""
        if anh_bien_so is None:
            return "", 0.0

        anh_sach = self._chuan_bi_anh_ocr(anh_bien_so)

        if self.loai_mo_hinh == "paddle" and self.mo_hinh is not None:
            anh_rgb = cv2.cvtColor(anh_sach, cv2.COLOR_GRAY2RGB)
            ket_qua = self.mo_hinh.ocr(anh_rgb, cls=True)
            chuoi_gop = []
            diem_gop = []
            for trang in ket_qua or []:
                for dong in trang or []:
                    if len(dong) >= 2 and dong[1]:
                        chuoi_gop.append(str(dong[1][0]))
                        diem_gop.append(float(dong[1][1]))
            chuoi_tho = " ".join(chuoi_gop).strip()
            do_tin_cay = sum(diem_gop) / len(diem_gop) if diem_gop else 0.0
            return chuoi_tho, round(do_tin_cay, 4)

        if self.loai_mo_hinh == "torch" and self.mo_hinh is not None:
            import torch
            mang_anh = anh_sach.astype(np.float32) / 255.0
            tensor_anh = torch.from_numpy(mang_anh).unsqueeze(0).unsqueeze(0)
            with torch.no_grad():
                dau_ra = self.mo_hinh(tensor_anh)
            if isinstance(dau_ra, tuple) and len(dau_ra) >= 2:
                return str(dau_ra[0]), float(dau_ra[1])
            return str(dau_ra), 0.75

        # Khi chưa gắn model/weight thực tế, trả về chuỗi rỗng để giao diện có thể nhập tay xác nhận
        return "", 0.0
