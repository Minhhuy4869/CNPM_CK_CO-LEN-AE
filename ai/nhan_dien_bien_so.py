from ai.ocr_bien_so import OcrBienSo
from ai.phat_hien_bien_so import PhatHienBienSo
from ai.tien_xu_ly_anh import tien_xu_ly_anh


class NhanDienBienSo:
    def __init__(self, duong_dan_detector, duong_dan_ocr):
        self.bo_phat_hien = PhatHienBienSo(duong_dan_detector)
        self.bo_ocr = OcrBienSo(duong_dan_ocr)

    def chuan_hoa_bien_so(self, chuoi_tho):
        """Lọc chỉ giữ chữ cái và chữ số viết hoa, ví dụ '63-B9 999.99' -> '63B999999'."""
        if not chuoi_tho:
            return ""
        ky_tu_hop_le = []
        for ky_tu in chuoi_tho.upper():
            if ky_tu.isalnum():
                ky_tu_hop_le.append(ky_tu)
        return "".join(ky_tu_hop_le)

    def dinh_dang_bien_so(self, bien_so_chuan):
        """Định dạng lại biển số cho dễ đọc, ví dụ '51H12345' -> '51H-123.45' hoặc '63B999999' -> '63-B9 999.99'."""
        bs = self.chuan_hoa_bien_so(bien_so_chuan)
        if len(bs) == 8:
            # Dạng biển 1 dòng thông dụng: 51H12345 -> 51H-123.45
            return f"{bs[:3]}-{bs[3:6]}.{bs[6:]}"
        if len(bs) == 9:
            # Dạng biển 2 dòng/5 số: 63B999999 -> 63-B9 999.99
            return f"{bs[:2]}-{bs[2:4]} {bs[4:7]}.{bs[7:]}"
        return bs

    def goi_y_loai_xe(self, bien_so_chuan):
        """Gợi ý loại xe theo quy ước LoaiXe: 'O_TO', 'XE_MAY', 'XE_DIEN' hoặc None."""
        bs = self.chuan_hoa_bien_so(bien_so_chuan)
        if len(bs) < 3:
            return None

        # Ký tự thứ 3 (hoặc thứ 4 với biển 2 dòng): nếu là chữ cái thường là ô tô hoặc xe máy
        ky_tu_3 = bs[2]
        if ky_tu_3.isalpha():
            if len(bs) == 8:
                # Biển 1 dòng thường là ô tô (VD: 51H-123.45) hoặc xe máy
                return "O_TO"
            return "XE_MAY"

        # Nếu ký tự thứ 3 là số (VD: 63B999999 -> bs[3] là 'B') thì kiểm tra ký tự thứ 4
        if len(bs) >= 4 and bs[3].isalpha():
            return "XE_MAY"

        return None

    def nhan_dien(self, anh_dau_vao):
        """Luôn trả về dict đúng theo quy ước của hệ thống."""
        ket_qua_mac_dinh = {
            "bien_so": "",
            "bien_so_chuan": "",
            "do_tin_cay": 0.0,
            "loai_xe_goi_y": None,
        }

        if self.bo_phat_hien.mo_hinh is None or self.bo_ocr.mo_hinh is None:
            return {
                **ket_qua_mac_dinh,
                "thong_bao": "Chưa cấu hình mô hình nhận diện biển số.",
            }

        anh_sach = tien_xu_ly_anh(anh_dau_vao)
        if anh_sach is None:
            return ket_qua_mac_dinh

        cac_vung_bien_so = self.bo_phat_hien.cat_vung_bien_so(anh_sach)

        bien_so_tot_nhat = ""
        do_tin_cay_cao_nhat = -1.0

        for vung_anh in cac_vung_bien_so:
            chuoi_tho, do_tin_cay = self.bo_ocr.doc_ky_tu(vung_anh)
            bs_chuan = self.chuan_hoa_bien_so(chuoi_tho)
            if bs_chuan and do_tin_cay >= do_tin_cay_cao_nhat:
                do_tin_cay_cao_nhat = do_tin_cay
                bien_so_tot_nhat = bs_chuan

        if not bien_so_tot_nhat:
            return ket_qua_mac_dinh

        return {
            "bien_so": self.dinh_dang_bien_so(bien_so_tot_nhat),
            "bien_so_chuan": bien_so_tot_nhat,
            "do_tin_cay": float(max(0.0, do_tin_cay_cao_nhat)),
            "loai_xe_goi_y": self.goi_y_loai_xe(bien_so_tot_nhat),
        }
