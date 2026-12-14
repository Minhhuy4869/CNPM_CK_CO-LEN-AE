from du_lieu.ket_noi_db import lay_mot_dong, lay_nhieu_dong, thuc_thi_ghi

def lay_danh_sach_don_gia():
    # lấy toàn bộ các dòng trong bảng DonGia
    sql = """
        SELECT "MaDG", "LoaiXe", "DonViTinh", "MucGia", "NgayApDung"
        FROM "DonGia"
        ORDER BY "MaDG" ASC
    """
    return lay_nhieu_dong(sql)

def lay_don_gia_theo_loai(loai_xe):
    sql = """
        SELECT "MaDG", "LoaiXe", "DonViTinh", "MucGia", "NgayApDung"
        FROM "DonGia"
        WHERE "LoaiXe" = %s
        ORDER BY "NgayApDung" DESC
        LIMIT 1
    """
    return lay_mot_dong(sql, (loai_xe,))

def sua_don_gia_db(ma_dg, muc_phi, don_vi_tinh, ngay_ap_dung):
    sql = """
        UPDATE "DonGia"
        SET "MucGia" = %s,
            "DonViTinh" = %s,
            "NgayApDung" = %s
        WHERE "MaDG" = %s
    """
    tham_so = (muc_phi, don_vi_tinh, ngay_ap_dung, ma_dg)
    return thuc_thi_ghi(sql, tham_so)

def lay_du_lieu_luot_gui_bao_cao(tu_ngay, den_ngay):
    sql = """
        SELECT lg."MaLG", lg."MaXe", lg."MaKV", lg."MaDG",
               lg."SoTienThu", lg."ThoiGianVao", lg."ThoiGianRa",
               lg."TrangThai",
               x."BienSo", x."LoaiXe",
               kv."TenKV", kv."MaTang"
        FROM "LuotGui" lg
        JOIN "Xe" x ON lg."MaXe" = x."MaXe"
        LEFT JOIN "KhuVuc" kv ON lg."MaKV" = kv."MaKV"
        WHERE lg."ThoiGianVao" >= %s
          AND lg."ThoiGianVao" <= %s
        ORDER BY lg."ThoiGianVao" ASC
    """
    return lay_nhieu_dong(sql, (tu_ngay, den_ngay))