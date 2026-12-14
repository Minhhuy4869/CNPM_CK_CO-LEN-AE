from du_lieu.kho_nhan_vien import (
    tim_nhan_vien_theo_tai_khoan,
    lay_phan_cong_theo_nv,
)

def kiem_tra_mat_khau(mat_khau_nhap, mat_khau_luu):
    if mat_khau_nhap is None or mat_khau_luu is None:
        return False
    return str(mat_khau_nhap) == str(mat_khau_luu)

def lay_url_theo_vai_tro(vai_tro):
    if vai_tro == "NHAN_VIEN_TRUC":
        return "/nhan-vien/quet-bien-so"
    if vai_tro == "NHAN_VIEN_TUAN":
        return "/nhan-vien/chon-vi-tri"
    if vai_tro == "QUAN_LY":
        return "/quan-ly/bao-cao"
    return "/dang-nhap"

def _khop_nhom_vai_tro_dang_nhap(vai_tro_db, vai_tro_chon):
    if vai_tro_chon is None or vai_tro_chon == "":
        return True
    if vai_tro_chon == "QUAN_LY":
        return vai_tro_db == "QUAN_LY"
    if vai_tro_chon == "NHAN_VIEN":
        return vai_tro_db in ("NHAN_VIEN_TRUC", "NHAN_VIEN_TUAN")
    return vai_tro_db == vai_tro_chon

def dang_nhap_he_thong(tai_khoan, mat_khau, vai_tro_chon=None):
    nhan_vien = tim_nhan_vien_theo_tai_khoan(tai_khoan)
    if nhan_vien is None:
        return {
            "thanh_cong": False,
            "thong_bao": "Tai khoan khong ton tai.",
            "nhan_vien": None,
            "redirect_url": "/dang-nhap",
        }
    dung_mat_khau = kiem_tra_mat_khau(mat_khau, nhan_vien.get("MatKhau"))
    if not dung_mat_khau:
        return {
            "thanh_cong": False,
            "thong_bao": "Mat khau khong dung.",
            "nhan_vien": None,
            "redirect_url": "/dang-nhap",
        }
    vai_tro_db = nhan_vien.get("VaiTro")
    if not _khop_nhom_vai_tro_dang_nhap(vai_tro_db, vai_tro_chon):
        return {
            "thanh_cong": False,
            "thong_bao": "Vai tro dang nhap khong khop voi tai khoan.",
            "nhan_vien": None,
            "redirect_url": "/dang-nhap",
        }
    ds_phan_cong = lay_phan_cong_theo_nv(nhan_vien["MaNV"])
    ma_tang_phu_trach = None
    if len(ds_phan_cong) > 0:
        ma_tang_phu_trach = ds_phan_cong[0].get("MaTang")
    thong_tin_phien = {
        "MaNV": nhan_vien["MaNV"],
        "HoTen": nhan_vien["HoTen"],
        "SDT": nhan_vien.get("SDT"),
        "TaiKhoan": nhan_vien["TaiKhoan"],
        "VaiTro": vai_tro_db,
        "MaTang": ma_tang_phu_trach,
    }
    return {
        "thanh_cong": True,
        "thong_bao": "Dang nhap thanh cong.",
        "nhan_vien": thong_tin_phien,
        "redirect_url": lay_url_theo_vai_tro(vai_tro_db),
    }
def kiem_tra_quyen_vai_tro(vai_tro_hien_tai, vai_tro_cho_phep):
    if vai_tro_hien_tai is None:
        return False
    if isinstance(vai_tro_cho_phep, str):
        return vai_tro_hien_tai == vai_tro_cho_phep
    return vai_tro_hien_tai in vai_tro_cho_phep

def kiem_tra_phu_trach_tang(ma_nv, ma_tang):
    if not ma_nv or not ma_tang:
        return False
    ds_phan_cong = lay_phan_cong_theo_nv(ma_nv)
    for pc in ds_phan_cong:
        if pc.get("MaTang") == ma_tang:
            return True
    return False