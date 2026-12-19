from datetime import datetime, timedelta
import uuid
from du_lieu.kho_gia_bao_cao import (
    lay_danh_sach_don_gia,
    lay_du_lieu_luot_gui_bao_cao,
    sua_don_gia_db,
)
from du_lieu.kho_khu_vuc import (
    lay_khu_vuc_theo_tang,
    lay_tat_ca_tang,
    sua_khu_vuc_db,
    sua_tang_db,
    tao_khu_vuc_db,
    tao_tang_db,
    xoa_khu_vuc_db,
    xoa_tang_db,
)
from du_lieu.kho_nhan_vien import (
    cap_nhat_phan_cong_tang_db,
    lay_phan_cong_theo_nv,
    lay_tat_ca_nhan_vien,
    luu_phan_cong_tang,
    sua_nhan_vien_db,
    tao_nhan_vien_db,
    xoa_nhan_vien_db,
)

def _tao_ma_quan_tri(tien_to):
    return tien_to + uuid.uuid4().hex[:6].upper()

def _chuyen_sang_datetime(gia_tri, mac_dinh):
    if gia_tri is None or gia_tri == "":
        return mac_dinh
    if isinstance(gia_tri, datetime):
        return gia_tri
    try:
        return datetime.fromisoformat(str(gia_tri))
    except Exception:
        return mac_dinh

def _lay_khoang_ngay_bo_loc(bo_loc):
    if not isinstance(bo_loc, dict):
        bo_loc = {}
    ngay_hien_tai = datetime.now()
    mac_dinh_tu = datetime(ngay_hien_tai.year, ngay_hien_tai.month, 1, 0, 0, 0)
    mac_dinh_den = datetime(ngay_hien_tai.year, ngay_hien_tai.month, ngay_hien_tai.day, 23, 59, 59)
    if bo_loc.get("tu_ngay") or bo_loc.get("den_ngay"):
        tu_ngay = _chuyen_sang_datetime(bo_loc.get("tu_ngay"), mac_dinh_tu)
        den_ngay = _chuyen_sang_datetime(bo_loc.get("den_ngay"), mac_dinh_den)
        if bo_loc.get("tu_ngay") and len(str(bo_loc["tu_ngay"])) == 10:
            tu_ngay = datetime(tu_ngay.year, tu_ngay.month, tu_ngay.day, 0, 0, 0)
        if bo_loc.get("den_ngay") and len(str(bo_loc["den_ngay"])) == 10:
            den_ngay = datetime(den_ngay.year, den_ngay.month, den_ngay.day, 23, 59, 59)
        return (tu_ngay, den_ngay)
    ky_bao_cao = bo_loc.get("ky", "THANG")
    if ky_bao_cao == "TUAN":
        dau_tuan = ngay_hien_tai - timedelta(days=ngay_hien_tai.weekday())
        tu_ngay = datetime(dau_tuan.year, dau_tuan.month, dau_tuan.day, 0, 0, 0)
        den_ngay = datetime(ngay_hien_tai.year, ngay_hien_tai.month, ngay_hien_tai.day, 23, 59, 59)
        return (tu_ngay, den_ngay)
    return (mac_dinh_tu, mac_dinh_den)

def _xac_dinh_khung_gio(thoi_diem):
    if not isinstance(thoi_diem, datetime):
        try:
            thoi_diem = datetime.fromisoformat(str(thoi_diem))
        except Exception:
            return None
    gio = thoi_diem.hour
    if 6 <= gio < 9:
        return "06h-09h"
    if 9 <= gio < 12:
        return "09h-12h"
    if 12 <= gio < 17:
        return "12h-17h"
    if 17 <= gio < 22:
        return "17h-22h"
    return None

def lay_danh_sach_nv():
    danh_sach = lay_tat_ca_nhan_vien()
    ket_qua = []
    for nv in danh_sach:
        item = dict(nv)
        ds_pc = lay_phan_cong_theo_nv(item["MaNV"])
        if len(ds_pc) > 0:
            item["MaTang"] = ds_pc[0].get("MaTang")
        else:
            item["MaTang"] = None
        ket_qua.append(item)
    return ket_qua

def them_nv(du_lieu):
    truong_bat_buoc = ("HoTen", "TaiKhoan", "MatKhau", "VaiTro")
    if any(not du_lieu.get(truong) for truong in truong_bat_buoc):
        return {
            "thanh_cong": False,
            "thong_bao": "Vui lòng nhập họ tên, tài khoản, mật khẩu và vai trò.",
        }
    ma_nv = du_lieu.get("MaNV") or _tao_ma_quan_tri("NV")
    thong_tin_nv = {
        "MaNV": ma_nv,
        "HoTen": du_lieu["HoTen"],
        "SDT": du_lieu.get("SDT") or du_lieu.get("SoDienThoai", ""),
        "TaiKhoan": du_lieu["TaiKhoan"],
        "MatKhau": du_lieu["MatKhau"],
        "VaiTro": du_lieu["VaiTro"],
    }
    ok_nv = tao_nhan_vien_db(thong_tin_nv)
    if not ok_nv:
        return {"thanh_cong": False, "thong_bao": "Them nhan vien that bai."}
    ma_tang = du_lieu.get("MaTang")
    if ma_tang:
        hom_nay = datetime.now()
        thong_tin_pc = {
            "MaPC": _tao_ma_quan_tri("PC"),
            "MaNV": ma_nv,
            "MaTang": ma_tang,
            "NgayBatDau": hom_nay,
            "NgayKetThuc": None,
        }
        luu_phan_cong_tang(thong_tin_pc)
    return {"thanh_cong": True, "thong_bao": "Them nhan vien thanh cong.", "MaNV": ma_nv}

def sua_nv(ma_nv, du_lieu):
    if any(not du_lieu.get(truong) for truong in ("HoTen", "TaiKhoan", "VaiTro")):
        return {
            "thanh_cong": False,
            "thong_bao": "Vui lòng nhập họ tên, tài khoản và vai trò.",
        }
    thong_tin_nv = {
        "HoTen": du_lieu["HoTen"],
        "SDT": du_lieu.get("SDT") or du_lieu.get("SoDienThoai", ""),
        "TaiKhoan": du_lieu["TaiKhoan"],
        "MatKhau": du_lieu.get("MatKhau") or None,
        "VaiTro": du_lieu["VaiTro"],
    }
    ok_nv = sua_nhan_vien_db(ma_nv, thong_tin_nv)
    if not ok_nv:
        return {"thanh_cong": False, "thong_bao": "Sua nhan vien that bai."}
    ma_tang = du_lieu.get("MaTang")
    if ma_tang:
        hom_nay = datetime.now()
        ok_phan_cong = cap_nhat_phan_cong_tang_db(
            ma_nv,
            ma_tang,
            _tao_ma_quan_tri("PC"),
            hom_nay.date(),
        )
        if not ok_phan_cong:
            return {"thanh_cong": False, "thong_bao": "Cập nhật tầng phụ trách thất bại."}
    return {"thanh_cong": True, "thong_bao": "Cap nhat nhan vien thanh cong."}

def xoa_nv(ma_nv):
    ok = xoa_nhan_vien_db(ma_nv)
    if ok:
        return {"thanh_cong": True, "thong_bao": "Xoa nhan vien thanh cong."}
    return {"thanh_cong": False, "thong_bao": "Xoa nhan vien that bai."}

def lay_tong_quan_tang_kv():
    ds_tang = lay_tat_ca_tang()
    tong_quan = []
    for tang in ds_tang:
        item_tang = dict(tang)
        ma_tang = item_tang["MaTang"]
        ds_kv = lay_khu_vuc_theo_tang(ma_tang)
        tong_suc_chua = 0
        tong_hien_tai = 0
        for kv in ds_kv:
            tong_suc_chua += int(kv.get("SucChua") or 0)
            tong_hien_tai += int(kv.get("SoLuongHienTai") or 0)
        item_tang["TongSucChua"] = tong_suc_chua
        item_tang["TongSoLuongHienTai"] = tong_hien_tai
        item_tang["DanhSachKhuVuc"] = ds_kv
        tong_quan.append(item_tang)
    return tong_quan

def them_tang_moi(ten_tang):
    ma_tang = _tao_ma_quan_tri("TANG")
    ok = tao_tang_db(ma_tang, ten_tang, "CON_CHO")
    if ok:
        return {"thanh_cong": True, "thong_bao": "Them tang thanh cong.", "MaTang": ma_tang}
    return {"thanh_cong": False, "thong_bao": "Them tang that bai."}

def sua_tang_moi(ma_tang, ten_tang, trang_thai):
    ok = sua_tang_db(ma_tang, ten_tang, trang_thai)
    if ok:
        return {"thanh_cong": True, "thong_bao": "Sua tang thanh cong."}
    return {"thanh_cong": False, "thong_bao": "Sua tang that bai."}

def xoa_tang_moi(ma_tang):
    ok = xoa_tang_db(ma_tang)
    if ok:
        return {"thanh_cong": True, "thong_bao": "Xoa tang thanh cong."}
    return {"thanh_cong": False, "thong_bao": "Xoa tang that bai."}

def them_khu_moi(du_lieu):
    ma_kv = du_lieu.get("MaKV") or _tao_ma_quan_tri("KV")
    thong_tin_kv = {
        "MaKV": ma_kv,
        "MaTang": du_lieu["MaTang"],
        "TenKV": du_lieu["TenKV"],
        "SucChua": int(du_lieu["SucChua"]),
        "SoLuongHienTai": int(du_lieu.get("SoLuongHienTai", 0)),
        "TrangThai": du_lieu.get("TrangThai", "CON_CHO"),
    }
    ok = tao_khu_vuc_db(thong_tin_kv)
    if ok:
        return {"thanh_cong": True, "thong_bao": "Them khu vuc thanh cong.", "MaKV": ma_kv}
    return {"thanh_cong": False, "thong_bao": "Them khu vuc that bai."}

def sua_khu_moi(ma_kv, du_lieu):
    thong_tin_kv = {
        "MaTang": du_lieu["MaTang"],
        "TenKV": du_lieu["TenKV"],
        "SucChua": int(du_lieu["SucChua"]),
        "TrangThai": du_lieu.get("TrangThai", "CON_CHO"),
    }
    ok = sua_khu_vuc_db(ma_kv, thong_tin_kv)
    if ok:
        return {"thanh_cong": True, "thong_bao": "Sua khu vuc thanh cong."}
    return {"thanh_cong": False, "thong_bao": "Sua khu vuc that bai."}

def xoa_khu_moi(ma_kv):
    ok = xoa_khu_vuc_db(ma_kv)
    if ok:
        return {"thanh_cong": True, "thong_bao": "Xoa khu vuc thanh cong."}
    return {"thanh_cong": False, "thong_bao": "Xoa khu vuc that bai."}

def lay_bang_gia():
    return lay_danh_sach_don_gia()

def luu_muc_gia(ma_dg, muc_phi):
    danh_sach_gia = lay_danh_sach_don_gia()
    don_vi_tinh = "1 ngày"
    ngay_ap_dung = datetime.now()
    for dg in danh_sach_gia:
        if dg.get("MaDG") == ma_dg:
            don_vi_tinh = dg.get("DonViTinh") or "1 ngay"
            break
    ok = sua_don_gia_db(ma_dg, float(muc_phi), don_vi_tinh, ngay_ap_dung)
    if ok:
        return {"thanh_cong": True, "thong_bao": "Cap nhat muc gia thanh cong."}
    return {"thanh_cong": False, "thong_bao": "Cap nhat muc gia that bai."}

def tong_hop_doanh_thu(bo_loc=None):
    if not isinstance(bo_loc, dict):
        bo_loc = {}
    loai_xe_loc = bo_loc.get("LoaiXe")
    tu_ngay, den_ngay = _lay_khoang_ngay_bo_loc(bo_loc)
    ds_luot = lay_du_lieu_luot_gui_bao_cao(tu_ngay, den_ngay)
    doanh_thu_theo_ngay = {}
    ty_trong_loai_xe = {
        "O_TO": 0.0,
        "XE_MAY": 0.0,
        "XE_DIEN": 0.0,
    }
    tong_doanh_thu = 0.0
    for dong in ds_luot:
        loai_xe = dong.get("LoaiXe")
        if loai_xe_loc and loai_xe_loc != "ALL" and loai_xe != loai_xe_loc:
            continue
        tien_thu = float(dong.get("SoTienThu") or 0)
        tong_doanh_thu += tien_thu
        if loai_xe in ty_trong_loai_xe:
            ty_trong_loai_xe[loai_xe] += tien_thu
        elif loai_xe:
            ty_trong_loai_xe[loai_xe] = ty_trong_loai_xe.get(loai_xe, 0.0) + tien_thu
        thoi_gian_vao = dong.get("ThoiGianVao")
        if isinstance(thoi_gian_vao, datetime):
            ngay_key = thoi_gian_vao.strftime("%Y-%m-%d")
        else:
            ngay_key = str(thoi_gian_vao)[:10]
        doanh_thu_theo_ngay[ngay_key] = doanh_thu_theo_ngay.get(ngay_key, 0.0) + tien_thu
    bieu_do_duong = []
    for ngay_key in sorted(doanh_thu_theo_ngay.keys()):
        bieu_do_duong.append({
            "ngay": ngay_key,
            "doanh_thu": doanh_thu_theo_ngay[ngay_key],
        })
    return {
        "tong_doanh_thu": tong_doanh_thu,
        "bieu_do_duong": bieu_do_duong,
        "bieu_do_tron": ty_trong_loai_xe,
    }

def tong_hop_luu_luong(bo_loc=None):
    if not isinstance(bo_loc, dict):
        bo_loc = {}
    ma_tang_loc = bo_loc.get("MaTang")
    ma_kv_loc = bo_loc.get("MaKV")
    ten_kv_loc = bo_loc.get("TenKV")
    tu_ngay, den_ngay = _lay_khoang_ngay_bo_loc(bo_loc)
    ds_luot = lay_du_lieu_luot_gui_bao_cao(tu_ngay, den_ngay)
    cac_khung_gio = ["06h-09h", "09h-12h", "12h-17h", "17h-22h"]
    theo_khung_gio = {}
    for kg in cac_khung_gio:
        theo_khung_gio[kg] = {"xe_vao": 0, "xe_ra": 0}
    theo_tang_kv = {}
    tong_xe_vao = 0
    tong_xe_ra = 0
    for dong in ds_luot:
        ma_tang = dong.get("MaTang")
        ma_kv = dong.get("MaKV")

        if ma_tang_loc and ma_tang != ma_tang_loc:
            continue
        if ma_kv_loc and ma_kv != ma_kv_loc:
            continue
        if ten_kv_loc and (dong.get("TenKV") or "") != ten_kv_loc:
            continue
        thoi_gian_vao = dong.get("ThoiGianVao")
        if thoi_gian_vao is not None:
            tong_xe_vao += 1
            kg_vao = _xac_dinh_khung_gio(thoi_gian_vao)
            if kg_vao in theo_khung_gio:
                theo_khung_gio[kg_vao]["xe_vao"] += 1
        trang_thai = dong.get("TrangThai")
        thoi_gian_ra = dong.get("ThoiGianRa")
        if trang_thai == "DA_RA" and thoi_gian_ra is not None:
            tong_xe_ra += 1
            kg_ra = _xac_dinh_khung_gio(thoi_gian_ra)
            if kg_ra in theo_khung_gio:
                theo_khung_gio[kg_ra]["xe_ra"] += 1
        nhom_key = ma_kv if ma_kv else (ma_tang if ma_tang else "CHUA_XEP_KHU")
        if nhom_key not in theo_tang_kv:
            theo_tang_kv[nhom_key] = {
                "MaTang": ma_tang,
                "MaKV": ma_kv,
                "TenKV": dong.get("TenKV") or "Chua xep khu",
                "luot_vao": 0,
                "luot_ra": 0,
            }
        if thoi_gian_vao is not None:
            theo_tang_kv[nhom_key]["luot_vao"] += 1
        if trang_thai == "DA_RA":
            theo_tang_kv[nhom_key]["luot_ra"] += 1
    return {
        "tong_xe_vao": tong_xe_vao,
        "tong_xe_ra": tong_xe_ra,
        "theo_khung_gio": theo_khung_gio,
        "theo_khu_vuc": list(theo_tang_kv.values()),
    }

def xuat_bao_cao(loai_bao_cao, dinh_dang="json", bo_loc=None):
    ma_loai = str(loai_bao_cao or "").upper()
    if ma_loai in ("LUU_LUONG", "LUU LUONG"):
        du_lieu = tong_hop_luu_luong(bo_loc)
        loai_bao_cao = "LUU_LUONG"
    else:
        loai_bao_cao = "DOANH_THU"
        du_lieu = tong_hop_doanh_thu(bo_loc)
    return {
        "loai_bao_cao": loai_bao_cao,
        "dinh_dang": dinh_dang,
        "du_lieu": du_lieu,
    }