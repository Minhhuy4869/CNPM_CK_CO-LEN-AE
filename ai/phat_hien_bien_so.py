import os
from ultralytics import YOLO


class PhatHienBienSo:
    def __init__(self, duong_dan_model=""):
        self.duong_dan_model = duong_dan_model
        self.mo_hinh = None
        self._nap_mo_hinh()

    def _nap_mo_hinh(self):
        if self.duong_dan_model and os.path.isfile(self.duong_dan_model):
            try:
                self.mo_hinh = YOLO(self.duong_dan_model)
            except Exception:
                self.mo_hinh = None

    def cat_vung_bien_so(self, anh_da_xu_ly):
        if anh_da_xu_ly is None:
            return []

        if self.mo_hinh is None:
            return [anh_da_xu_ly]

        chieu_cao, chieu_rong = anh_da_xu_ly.shape[:2]
        ket_qua = self.mo_hinh(anh_da_xu_ly, verbose=False)
        danh_sach_cat = []

        for dong in ket_qua:
            if dong.boxes is None or dong.boxes.xyxy is None:
                continue
            for hop in dong.boxes.xyxy.tolist():
                x1 = max(0, min(chieu_rong - 1, int(hop[0])))
                y1 = max(0, min(chieu_cao - 1, int(hop[1])))
                x2 = max(0, min(chieu_rong, int(hop[2])))
                y2 = max(0, min(chieu_cao, int(hop[3])))
                if x2 > x1 and y2 > y1:
                    danh_sach_cat.append(anh_da_xu_ly[y1:y2, x1:x2])

        if not danh_sach_cat:
            danh_sach_cat.append(anh_da_xu_ly)

        return danh_sach_cat