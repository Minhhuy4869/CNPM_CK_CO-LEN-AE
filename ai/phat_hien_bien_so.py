import os
from ultralytics import YOLO


class PhatHienBienSo:
    def __init__(self, duong_dan_model="yolov8n.pt"):
        self.mo_hinh = None
        if duong_dan_model:
            # Nếu truyền đường dẫn file nhưng chưa có trên máy thì tự rơi về tên model để YOLO tải
            model_su_dung = (
                duong_dan_model
                if os.path.exists(duong_dan_model)
                else ("yolov8n.pt" if "/" in duong_dan_model or "\\" in duong_dan_model else duong_dan_model)
            )
            self.mo_hinh = YOLO(model_su_dung)

    def cat_vung_bien_so(self, anh_da_xu_ly):
        if anh_da_xu_ly is None or self.mo_hinh is None:
            return []

        ket_qua = self.mo_hinh(anh_da_xu_ly, verbose=False)
        danh_sach_cat = []

        for dong in ket_qua:
            if dong.boxes is None:
                continue
            for hop in dong.boxes.xyxy.tolist():
                x1, y1, x2, y2 = [int(gia_tri) for gia_tri in hop[:4]]
                if x2 > x1 and y2 > y1:
                    danh_sach_cat.append(anh_da_xu_ly[y1:y2, x1:x2])

        # Nếu không cắt được vùng nào thì trả về cả ảnh để OCR thử đọc luôn
        if not danh_sach_cat:
            danh_sach_cat.append(anh_da_xu_ly)

        return danh_sach_cat
