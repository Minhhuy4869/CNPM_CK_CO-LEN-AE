from ai.ocr_bien_so import OcrBienSo
from ai.phat_hien_bien_so import PhatHienBienSo
from ai.tien_xu_ly_anh import tien_xu_ly_anh


class NhanDienBienSo:
    def __init__(self, duong_dan_detector, duong_dan_ocr):
        self.bo_phat_hien = PhatHienBienSo(duong_dan_detector)
        self.bo_ocr = OcrBienSo(duong_dan_ocr)

    def chuan_hoa_bien_so(self, chuoi_tho):
        if not chuoi_tho:
            return ""
        ky_tu_hop_le = [ky_tu for ky_tu in str(chuoi_tho).upper() if ky_tu.isalnum()]
        return "".join(ky_tu_hop_le)

    def dinh_dang_bien_so(self, bien_so_chuan):
        bs = self.chuan_hoa_bien_so(bien_so_chuan)
        if len(bs) == 8:
            return f"{bs[:3]}-{bs[3:6]}.{bs[6:]}"
        if len(bs) == 9:
            return f"{bs[:2]}-{bs[2:4]} {bs[4:7]}.{bs[7:]}"
        return bs

    def goi_y_loai_xe(self, bien_so_chuan):
        bs = self.chuan_hoa_bien_so(bien_so_chuan)
        if len(bs) < 4:
            return None

        if "MD" in bs[2:5] or "ED" in bs[2:5] or "XD" in bs[2:5]:
            return "XE_DIEN"

        if bs[2].isalpha():
            return "O_TO" if len(bs) == 8 else "XE_MAY"

        if bs[3].isalpha():
            return "XE_MAY"

        return None

    def nhan_dien(self, anh_dau_vao):
        ket_qua_mac_dinh = {
            "bien_so": "",
            "bien_so_chuan": "",
            "do_tin_cay": 0.0,
            "loai_xe_goi_y": None,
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