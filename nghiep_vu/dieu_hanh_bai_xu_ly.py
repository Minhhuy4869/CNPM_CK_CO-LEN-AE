from datetime import datetime
from threading import Lock
import uuid
from config import cau_hinh
from du_lieu.ket_noi_db import thuc_thi_ghi
from du_lieu.kho_gia_bao_cao import lay_don_gia_theo_loai
from du_lieu.kho_khu_vuc import (
    cap_nhat_so_luong_khu,
    lay_tat_ca_tang,
    lay_khu_vuc_theo_tang,
    lay_mot_khu_vuc,
)
from du_lieu.kho_luot_gui import (
    cap_nhat_xe_ra_db,
    gan_khu_va_thu_tu_luot_gui,
    lay_luot_gui_dang_cho_khu,
    lay_luot_gui_dang_gui_theo_xe,
    tao_luot_gui_db,
    tao_xe_db,
    tim_luot_gui_theo_bien_so_gan_dung,
    tim_xe_theo_bien_so,
)

try:
    from ai import NhanDienBienSo
except Exception:
    NhanDienBienSo = None

_bo_nhan_dien = None
_duong_dan_bo_nhan_dien = None
_khoa_nhan_dien = Lock()

def _lay_thoi_diem_hien_tai(thoi_gian=None):
    if thoi_gian is None:
        return datetime.now()
    if isinstance(thoi_gian, datetime):
        return thoi_gian
    try:
        return datetime.fromisoformat(str(thoi_gian))
    except Exception:
        return datetime.now()

def _tao_ma_ngan(tien_to):
    ma_ngau_nhien = uuid.uuid4().hex[:6].upper()
    return tien_to + ma_ngau_nhien

def quet_bien_so_xe(anh_dau_vao):
    global _bo_nhan_dien, _duong_dan_bo_nhan_dien
    if NhanDienBienSo is None:
        return {
            "bien_so": "",
            "bien_so_chuan": "",
            "do_tin_cay": 0.0,
            "loai_xe_goi_y": None,
            "thong_bao": "Chưa cấu hình mô hình nhận diện biển số.",
        }
    duong_dan_det = getattr(cau_hinh, "DUONG_DAN_WEIGHT_DETECTOR", "")
    duong_dan_ocr = getattr(cau_hinh, "DUONG_DAN_WEIGHT_OCR", "")
    duong_dan_hien_tai = (duong_dan_det, duong_dan_ocr)
    with _khoa_nhan_dien:
        if _bo_nhan_dien is None or _duong_dan_bo_nhan_dien != duong_dan_hien_tai:
            _bo_nhan_dien = NhanDienBienSo(duong_dan_det, duong_dan_ocr)
            _duong_dan_bo_nhan_dien = duong_dan_hien_tai
        return _bo_nhan_dien.nhan_dien(anh_dau_vao)

def lay_trang_thai_khoa_quet():
    xe_cho = lay_luot_gui_dang_cho_khu()
    if xe_cho is not None:
        return {
            "bi_khoa": True,
            "xe_cho": xe_cho,
        }
    return {
        "bi_khoa": False,
        "xe_cho": None,
    }

def dam_bao_ton_tai_xe(bien_so, loai_xe):
    bien_so_sach = str(bien_so).strip().upper()
    xe_da_co = tim_xe_theo_bien_so(bien_so_sach)
    if xe_da_co is not None:
        return xe_da_co
    ma_xe_moi = _tao_ma_ngan("XE")
    xe_moi = tao_xe_db(ma_xe_moi, bien_so_sach, loai_xe)
    if xe_moi is not None:
        return xe_moi
    return {
        "MaXe": ma_xe_moi,
        "BienSo": bien_so_sach,
        "LoaiXe": loai_xe,
    }

def tinh_tien_vao_theo_ngay(loai_xe):
    don_gia = lay_don_gia_theo_loai(loai_xe)
    if don_gia is None:
        return ("", 0.0)
    ma_dg = don_gia.get("MaDG", "")
    muc_gia = don_gia.get("MucGia")
    if muc_gia is None:
        muc_gia = don_gia.get("MucPhi", 0)
    return (ma_dg, float(muc_gia))

def luu_xe_vao(bien_so, loai_xe, ma_nv_truc, thoi_gian_vao=None):
    xe = dam_bao_ton_tai_xe(bien_so, loai_xe)
    luot_gui_dang_gui = lay_luot_gui_dang_gui_theo_xe(xe["MaXe"])
    if luot_gui_dang_gui is not None:
        khu_vuc_hien_tai = lay_mot_khu_vuc(luot_gui_dang_gui.get("MaKV")) if luot_gui_dang_gui.get("MaKV") else None
        vi_tri_hien_tai = khu_vuc_hien_tai.get("TenKV") if khu_vuc_hien_tai else "đang chờ xếp khu"
        return {
            "thanh_cong": False,
            "bi_khoa": False,
            "thong_bao": f"Xe {xe['BienSo']} vẫn đang gửi tại {vi_tri_hien_tai}.",
            "luot_gui": None,
            "xe_cho": luot_gui_dang_gui,
        }
    ma_dg, muc_phi_ngay = tinh_tien_vao_theo_ngay(loai_xe)
    thoi_diem_vao = _lay_thoi_diem_hien_tai(thoi_gian_vao)
    thong_tin_lg = {
        "MaLG": _tao_ma_ngan("LG"),
        "MaXe": xe["MaXe"],
        "MaKV": None,
        "MaDG": ma_dg if ma_dg != "" else None,
        "ThuTuViTri": None,
        "SoTienThu": muc_phi_ngay,
        "ThoiGianVao": thoi_diem_vao,
        "ThoiGianRa": None,
        "TrangThai": "CHO_CHON_KHU",
    }
    luot_gui_moi = tao_luot_gui_db(thong_tin_lg)
    if luot_gui_moi is None:
        return {
            "thanh_cong": False,
            "bi_khoa": False,
            "thong_bao": "Luu luot gui vao that bai.",
            "luot_gui": None,
            "xe_cho": None,
        }
    luot_gui_moi["BienSo"] = xe["BienSo"]
    luot_gui_moi["LoaiXe"] = xe["LoaiXe"]
    luot_gui_moi["MaNV_Truc"] = ma_nv_truc
    return {
        "thanh_cong": True,
        "bi_khoa": True,
        "thong_bao": "Da ghi nhan xe vao, cho nhan vien tuan chon khu.",
        "luot_gui": luot_gui_moi,
        "xe_cho": luot_gui_moi,
    }

def lay_khu_vuc_de_chon(ma_tang):
    danh_sach_kv = lay_khu_vuc_theo_tang(ma_tang)
    ket_qua = []
    for kv in danh_sach_kv:
        item = dict(kv)
        suc_chua = int(item.get("SucChua") or 0)
        so_luong = int(item.get("SoLuongHienTai") or 0)
        trang_thai_goc = item.get("TrangThai") or "CON_CHO"
        if trang_thai_goc == "DONG_CUA":
            trang_thai_hien_tai = "DONG_CUA"
        elif so_luong >= suc_chua and suc_chua > 0:
            trang_thai_hien_tai = "DAY"
        else:
            trang_thai_hien_tai = "CON_CHO"
        item["TrangThai"] = trang_thai_hien_tai
        item["ChoTrong"] = max(0, suc_chua - so_luong)
        ket_qua.append(item)
    return ket_qua

def lay_tat_ca_khu_vuc_de_chon():
    ket_qua = []
    for tang in lay_tat_ca_tang():
        ma_tang = tang.get("MaTang")
        for khu_vuc in lay_khu_vuc_de_chon(ma_tang):
            khu_vuc["TenTang"] = tang.get("TenTang")
            ket_qua.append(khu_vuc)
    return ket_qua

def tinh_thu_tu_vi_tri_moi(khu_vuc):
    so_luong_cu = int(khu_vuc.get("SoLuongHienTai") or 0)
    suc_chua = int(khu_vuc.get("SucChua") or 0)
    vi_tri_moi = so_luong_cu + 1
    so_luong_moi = so_luong_cu + 1
    if suc_chua > 0 and so_luong_moi >= suc_chua:
        trang_thai_moi = "DAY"
    else:
        trang_thai_moi = "CON_CHO"
    return (vi_tri_moi, trang_thai_moi)

def chon_khu_cho_xe(ma_lg, ma_kv, ma_nv_tuan):
    khu_vuc = lay_mot_khu_vuc(ma_kv)
    if khu_vuc is None:
        return {
            "thanh_cong": False,
            "bi_khoa": True,
            "thong_bao": "Khong tim thay khu vuc.",
        }
    trang_thai_kv = khu_vuc.get("TrangThai") or "CON_CHO"
    suc_chua = int(khu_vuc.get("SucChua") or 0)
    so_luong_hien_tai = int(khu_vuc.get("SoLuongHienTai") or 0)
    if trang_thai_kv == "DONG_CUA":
        return {
            "thanh_cong": False,
            "bi_khoa": True,
            "thong_bao": "Khu vuc dang dong cua.",
        }
    if trang_thai_kv == "DAY" or (suc_chua > 0 and so_luong_hien_tai >= suc_chua):
        return {
            "thanh_cong": False,
            "bi_khoa": True,
            "thong_bao": "Khu vuc da het cho.",
        }
    vi_tri_moi, trang_thai_moi = tinh_thu_tu_vi_tri_moi(khu_vuc)
    so_luong_moi = so_luong_hien_tai + 1
    cap_nhat_kv = cap_nhat_so_luong_khu(ma_kv, so_luong_moi, trang_thai_moi)
    if not cap_nhat_kv:
        return {
            "thanh_cong": False,
            "bi_khoa": True,
            "thong_bao": "Cap nhat so luong khu vuc that bai.",
        }
    cap_nhat_lg = gan_khu_va_thu_tu_luot_gui(ma_lg, ma_kv, vi_tri_moi, "DA_XEP_KHU")
    if not cap_nhat_lg:
        return {
            "thanh_cong": False,
            "bi_khoa": True,
            "thong_bao": "Cap nhat khu cho luot gui that bai.",
        }
    return {
        "thanh_cong": True,
        "bi_khoa": False,
        "thong_bao": "Da xep khu thanh cong, mo khoa quet xe tiep theo.",
        "MaLG": ma_lg,
        "MaKV": ma_kv,
        "ThuTuViTri": vi_tri_moi,
        "MaViTri": dinh_dang_ma_vi_tri(vi_tri_moi),
        "MaNV_Tuan": ma_nv_tuan,
    }

def dinh_dang_ma_vi_tri(thu_tu_vi_tri):
    if thu_tu_vi_tri is None:
        return ""
    so = int(thu_tu_vi_tri)
    if so < 100:
        return "#" + f"{so:02d}"
    return "#" + str(so)

def tim_kiem_xe(tu_khoa_bien_so, ma_kv=None):
    danh_sach = tim_luot_gui_theo_bien_so_gan_dung(tu_khoa_bien_so, ma_kv)
    ket_qua_xe = []
    for dong in danh_sach:
        item = dict(dong)
        item["MaViTri"] = dinh_dang_ma_vi_tri(item.get("ThuTuViTri"))
        ket_qua_xe.append(item)
    return {
        "so_luong": len(ket_qua_xe),
        "danh_sach": ket_qua_xe,
    }

def tinh_phi_phat_sinh_qua_ngay(loai_xe):
    bang_phi = getattr(cau_hinh, "PHI_PHAT_SINH_QUA_NGAY", {})
    if isinstance(bang_phi, dict) and loai_xe in bang_phi:
        return float(bang_phi[loai_xe])
    return 0.0

def kiem_tra_xe_ra(bien_so, thoi_gian_ra=None):
    bien_so_sach = str(bien_so).strip().upper()
    xe = tim_xe_theo_bien_so(bien_so_sach)
    if xe is None:
        return {
            "tim_thay": False,
            "thong_bao": "Khong tim thay xe trong he thong.",
            "luot_gui": None,
            "qua_ngay": False,
            "phi_phat_sinh": 0.0,
            "tong_tien": 0.0,
        }
    luot_gui = lay_luot_gui_dang_gui_theo_xe(xe["MaXe"])
    if luot_gui is None or luot_gui.get("TrangThai") == "DA_RA":
        return {
            "tim_thay": False,
            "thong_bao": "Xe khong co luot gui chua hoan tat (DA_RA).",
            "luot_gui": None,
            "qua_ngay": False,
            "phi_phat_sinh": 0.0,
            "tong_tien": 0.0,
        }
    loai_xe = xe.get("LoaiXe")
    _, gia_ngay = tinh_tien_vao_theo_ngay(loai_xe)
    tien_hien_tai = float(luot_gui.get("SoTienThu") or gia_ngay)
    thoi_diem_vao = _lay_thoi_diem_hien_tai(luot_gui.get("ThoiGianVao"))
    thoi_diem_ra = _lay_thoi_diem_hien_tai(thoi_gian_ra)
    so_ngay_qua = (thoi_diem_ra.date() - thoi_diem_vao.date()).days
    qua_ngay = so_ngay_qua > 0
    phi_phat_sinh = 0.0
    if qua_ngay:
        phi_mot_ngay = tinh_phi_phat_sinh_qua_ngay(loai_xe)
        phi_phat_sinh = phi_mot_ngay * so_ngay_qua
    tong_tien = tien_hien_tai + phi_phat_sinh
    return {
        "tim_thay": True,
        "thong_bao": "Da tim thay luot gui, vui long xac nhan xe ra.",
        "luot_gui": luot_gui,
        "BienSo": xe["BienSo"],
        "LoaiXe": loai_xe,
        "qua_ngay": qua_ngay,
        "so_ngay_qua": max(0, so_ngay_qua),
        "phi_phat_sinh": phi_phat_sinh,
        "tong_tien": tong_tien,
    }

def hoan_tat_xe_ra(bien_so, loai_xe, so_tien_thu, ma_lg=None, thoi_gian_ra=None):
    bien_so_sach = str(bien_so).strip().upper()
    xe = tim_xe_theo_bien_so(bien_so_sach)
    if xe is None:
        return {
            "thanh_cong": False,
            "thong_bao": "Khong tim thay xe de hoan tat luot ra.",
        }
    luot_gui = lay_luot_gui_dang_gui_theo_xe(xe["MaXe"])
    if luot_gui is None:
        return {
            "thanh_cong": False,
            "thong_bao": "Khong tim thay luot gui dang hoat dong cua xe.",
        }
    ma_lg_can_cap_nhat = ma_lg if ma_lg else luot_gui["MaLG"]
    thoi_diem_ra = _lay_thoi_diem_hien_tai(thoi_gian_ra)
    tien_thu = float(so_tien_thu)
    ok_lg = cap_nhat_xe_ra_db(ma_lg_can_cap_nhat, thoi_diem_ra, tien_thu, "DA_RA")
    if not ok_lg:
        return {
            "thanh_cong": False,
            "thong_bao": "Cap nhat trang thai xe ra that bai.",
        }
    ma_kv = luot_gui.get("MaKV")
    if ma_kv:
        khu_vuc = lay_mot_khu_vuc(ma_kv)
        if khu_vuc is not None:
            so_luong_cu = int(khu_vuc.get("SoLuongHienTai") or 0)
            suc_chua = int(khu_vuc.get("SucChua") or 0)
            trang_thai_cu = khu_vuc.get("TrangThai") or "CON_CHO"
            so_luong_moi = max(0, so_luong_cu - 1)
            if trang_thai_cu == "DONG_CUA":
                trang_thai_moi = "DONG_CUA"
            elif trang_thai_cu == "DAY" and so_luong_moi < suc_chua:
                trang_thai_moi = "CON_CHO"
            elif so_luong_moi < suc_chua:
                trang_thai_moi = "CON_CHO"
            else:
                trang_thai_moi = trang_thai_cu
            cap_nhat_so_luong_khu(ma_kv, so_luong_moi, trang_thai_moi)
    return {
        "thanh_cong": True,
        "thong_bao": "Hoan tat xe ra thanh cong.",
        "MaLG": ma_lg_can_cap_nhat,
        "BienSo": bien_so_sach,
        "LoaiXe": loai_xe or xe.get("LoaiXe"),
        "SoTienThu": tien_thu,
        "ThoiGianRa": thoi_diem_ra.isoformat(),
        "TrangThai": "DA_RA",
    }
def don_du_lieu_cuoi_ngay():
    sql_don_ket = """
        DELETE FROM "LuotGui"
        WHERE "TrangThai" = %s
    """
    da_xoa = thuc_thi_ghi(sql_don_ket, ("CHO_CHON_KHU",))
    return {
        "thanh_cong": da_xoa,
        "thong_bao": "Da don cac ban ghi ket CHO_CHON_KHU cuoi ngay, giu nguyen DA_XEP_KHU va DA_RA.",
    }