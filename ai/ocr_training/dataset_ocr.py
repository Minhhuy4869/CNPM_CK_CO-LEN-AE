import os
import cv2
import numpy as np
import torch
from torch.utils.data import Dataset

from ai.tien_xu_ly_anh import tien_xu_ly_anh


BANG_KY_TU_MAC_DINH = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def chuan_hoa_nhan(chuoi_nhan, doi_d_thanh_d_thuong=True):
    """Chuẩn hóa nhãn biển số: viết hoa, bỏ khoảng trắng/dấu gạch/dấu chấm."""
    if chuoi_nhan is None:
        return ""

    ket_qua = str(chuoi_nhan).strip().upper()
    ket_qua = ket_qua.replace(" ", "")
    ket_qua = ket_qua.replace("-", "")
    ket_qua = ket_qua.replace(".", "")

    if doi_d_thanh_d_thuong:
        ket_qua = ket_qua.replace("Đ", "D")

    return ket_qua


def doc_bang_ky_tu(duong_dan_charset=None, co_chu_d=False):
    """Đọc bảng ký tự từ file; nếu chưa có thì dùng bộ mặc định."""
    if duong_dan_charset and os.path.isfile(duong_dan_charset):
        danh_sach_ky_tu = []
        file_obj = open(duong_dan_charset, "r", encoding="utf-8")
        for dong in file_obj:
            ky_tu = dong.strip("\r\n")
            if ky_tu != "" and ky_tu not in danh_sach_ky_tu:
                danh_sach_ky_tu.append(ky_tu)
        file_obj.close()
        return "".join(danh_sach_ky_tu)

    bang_ky_tu = BANG_KY_TU_MAC_DINH
    if co_chu_d and "Đ" not in bang_ky_tu:
        bang_ky_tu = bang_ky_tu + "Đ"
    return bang_ky_tu


def tach_dong_nhan(dong_text):
    """
    Tách 1 dòng nhãn thành (duong_dan_anh, nhan_bien_so).
    Hỗ trợ cả định dạng tab (path\tlabel) và định dạng cũ (imgs/train/a.jpg   30F 60947).
    """
    dong = dong_text.strip()
    if not dong:
        return "", ""

    if "\t" in dong:
        cac_phan = dong.split("\t", 1)
        return cac_phan[0].strip(), cac_phan[1].strip()

    # Tìm vị trí kết thúc tên file ảnh (.jpg, .png, .jpeg, .bmp)
    dong_thuong = dong.lower()
    cac_duoi_anh = [".jpg", ".jpeg", ".png", ".bmp", ".webp"]
    for duoi in cac_duoi_anh:
        vi_tri = dong_thuong.find(duoi)
        if vi_tri != -1:
            ket_thuc = vi_tri + len(duoi)
            duong_dan_anh = dong[:ket_thuc].strip()
            nhan_bien_so = dong[ket_thuc:].strip()
            return duong_dan_anh, nhan_bien_so

    return "", ""


def doc_danh_sach_mau(duong_dan_txt, thu_muc_goc_anh):
    """Đọc file train.txt hoặc val.txt và trả về danh sách (duong_dan_day_du, nhan_chuan)."""
    cac_mau = []
    if not os.path.isfile(duong_dan_txt):
        return cac_mau

    file_obj = open(duong_dan_txt, "r", encoding="utf-8")
    for dong in file_obj:
        duong_dan_anh, nhan_tho = tach_dong_nhan(dong)
        if not duong_dan_anh or not nhan_tho:
            continue

        # Ghép đường dẫn ảnh an toàn nếu file txt lưu dạng imgs/train/car_29.jpg
        if os.path.isabs(duong_dan_anh):
            duong_dan_day_du = duong_dan_anh
        else:
            duong_dan_day_du = os.path.normpath(os.path.join(thu_muc_goc_anh, duong_dan_anh))
            if not os.path.isfile(duong_dan_day_du) and duong_dan_anh.startswith("imgs/"):
                duong_dan_thu_2 = os.path.normpath(
                    os.path.join(thu_muc_goc_anh, duong_dan_anh[5:])
                )
                if os.path.isfile(duong_dan_thu_2):
                    duong_dan_day_du = duong_dan_thu_2

        nhan_chuan = chuan_hoa_nhan(nhan_tho, doi_d_thanh_d_thuong=True)
        if nhan_chuan:
            cac_mau.append((duong_dan_day_du, nhan_chuan))

    file_obj.close()
    return cac_mau


class DatasetBienSoOCR(Dataset):
    """Dataset ảnh biển số cho mô hình CRNN + CTC."""

    def __init__(
        self,
        duong_dan_txt,
        thu_muc_goc_anh,
        bang_ky_tu,
        chieu_cao=32,
        chieu_rong=128,
        la_tap_huan_luyen=False,
    ):
        self.thu_muc_goc_anh = thu_muc_goc_anh
        self.bang_ky_tu = bang_ky_tu
        self.chieu_cao = int(chieu_cao)
        self.chieu_rong = int(chieu_rong)
        self.la_tap_huan_luyen = la_tap_huan_luyen

        # Chỉ số 0 dành cho CTC blank, ký tự bắt đầu từ 1
        self.char_to_idx = {}
        vi_tri = 1
        for ky_tu in self.bang_ky_tu:
            self.char_to_idx[ky_tu] = vi_tri
            vi_tri = vi_tri + 1

        self.cac_mau = doc_danh_sach_mau(duong_dan_txt, thu_muc_goc_anh)

    def __len__(self):
        return len(self.cac_mau)

    def _ma_hoa_nhan(self, nhan_chuan):
        chi_so = []
        for ky_tu in nhan_chuan:
            if ky_tu in self.char_to_idx:
                chi_so.append(self.char_to_idx[ky_tu])
        return chi_so

    def _chuan_bi_anh(self, anh_bgr):
        anh_xam = cv2.cvtColor(anh_bgr, cv2.COLOR_BGR2GRAY)
        h_goc, w_goc = anh_xam.shape[:2]

        if h_goc <= 0 or w_goc <= 0:
            return np.zeros((self.chieu_cao, self.chieu_rong), dtype=np.float32)

        # Giữ tỷ lệ khung hình khi resize theo chiều cao chuẩn
        ty_le = float(self.chieu_cao) / float(h_goc)
        w_moi = int(round(w_goc * ty_le))
        if w_moi < 1:
            w_moi = 1
        if w_moi > self.chieu_rong:
            w_moi = self.chieu_rong

        anh_resize = cv2.resize(anh_xam, (w_moi, self.chieu_cao), interpolation=cv2.INTER_AREA)

        # Tăng cường nhẹ cho tập train để bớt lệch sáng/mờ
        if self.la_tap_huan_luyen:
            if np.random.rand() < 0.5:
                do_sang = float(np.random.uniform(0.8, 1.2))
                anh_resize = np.clip(anh_resize.astype(np.float32) * do_sang, 0, 255).astype(np.uint8)

        # Đệm nền trắng/xám sang bên phải cho đủ chieu_rong
        anh_dem = np.full((self.chieu_cao, self.chieu_rong), 127, dtype=np.uint8)
        anh_dem[:, :w_moi] = anh_resize

        # Chuẩn hóa về khoảng [-1, 1]
        anh_float = anh_dem.astype(np.float32) / 255.0
        anh_chuan = (anh_float - 0.5) / 0.5
        return anh_chuan

    def __getitem__(self, index):
        duong_dan_anh, nhan_chuan = self.cac_mau[index]
        anh_bgr = tien_xu_ly_anh(duong_dan_anh)

        # Nếu ảnh lỗi/không đọc được thì thử lấy mẫu kế tiếp để tránh sập giữa chừng
        if anh_bgr is None and len(self.cac_mau) > 1:
            thu_lai = (index + 1) % len(self.cac_mau)
            duong_dan_anh, nhan_chuan = self.cac_mau[thu_lai]
            anh_bgr = tien_xu_ly_anh(duong_dan_anh)

        if anh_bgr is None:
            anh_bgr = np.full((self.chieu_cao, self.chieu_rong, 3), 127, dtype=np.uint8)

        anh_chuan = self._chuan_bi_anh(anh_bgr)
        tensor_anh = torch.tensor(anh_chuan, dtype=torch.float32).unsqueeze(0)  # [1, H, W]

        nhan_ma_hoa = self._ma_hoa_nhan(nhan_chuan)
        if len(nhan_ma_hoa) == 0:
            nhan_ma_hoa = [1]

        tensor_nhan = torch.tensor(nhan_ma_hoa, dtype=torch.long)
        return tensor_anh, tensor_nhan, nhan_chuan, duong_dan_anh


def gop_batch_ocr(danh_sach_mau):
    """Gộp các mẫu thành batch cho CTCLoss."""
    danh_sach_anh = []
    danh_sach_nhan = []
    do_dai_nhan = []
    danh_sach_chuoi = []
    danh_sach_duong_dan = []

    for anh, nhan, chuoi_goc, duong_dan in danh_sach_mau:
        danh_sach_anh.append(anh)
        danh_sach_nhan.append(nhan)
        do_dai_nhan.append(nhan.numel())
        danh_sach_chuoi.append(chuoi_goc)
        danh_sach_duong_dan.append(duong_dan)

    batch_anh = torch.stack(danh_sach_anh, dim=0)  # [B, 1, H, W]
    batch_nhan = torch.cat(danh_sach_nhan, dim=0)   # [sum(L)]
    tensor_do_dai_nhan = torch.tensor(do_dai_nhan, dtype=torch.long)

    return batch_anh, batch_nhan, tensor_do_dai_nhan, danh_sach_chuoi, danh_sach_duong_dan