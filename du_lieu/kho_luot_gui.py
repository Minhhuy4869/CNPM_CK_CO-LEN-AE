from du_lieu.ket_noi_db import lay_mot_dong, lay_nhieu_dong, thuc_thi_ghi

def tim_xe_theo_bien_so(bien_so):
    #Tìm xem biển số bien_so đã từng có trong bảng Xe chưa
    sql = """
        SELECT "MaXe", "BienSo", "LoaiXe"
        FROM "Xe"
        WHERE "BienSo" = %s
        LIMIT 1
    """
    return lay_mot_dong(sql, (bien_so,))

def tao_xe_db(ma_xe, bien_so, loai_xe):
    #Thêm 1 chiếc xe mới vào bảng Xe
    sql = """
        INSERT INTO "Xe" ("MaXe", "BienSo", "LoaiXe")
        VALUES (%s, %s, %s)
    """
    # biến ket_qua nhận true hoặc false
    ket_qua = thuc_thi_ghi(sql, (ma_xe, bien_so, loai_xe))
    if ket_qua: #Nếu ket_qua là true, hàm tự tạo một dict chứa thông tin xe vừa lưu và trả về để tầng nghiệp vụ dùng tiếp, nếu false thì trả về none
        return {
            "MaXe": ma_xe,
            "BienSo": bien_so,
            "LoaiXe": loai_xe,
        }
    return None
def lay_luot_gui_dang_cho_khu(): #kiểm tra xem có lượt xe nào vừa quét vào cổng nhưng chưa được nhân viên tuần tra chọn khu hay không
    sql = """
        SELECT lg."MaLG", lg."MaXe", lg."MaKV", lg."MaDG",
               lg."ThuTuViTri", lg."SoTienThu", lg."ThoiGianVao",
               lg."ThoiGianRa", lg."TrangThai",
               x."BienSo", x."LoaiXe"
        FROM "LuotGui" lg
        JOIN "Xe" x ON lg."MaXe" = x."MaXe"
        WHERE lg."TrangThai" = %s
        ORDER BY lg."ThoiGianVao" ASC
        LIMIT 1
    """
    return lay_mot_dong(sql, ("CHO_CHON_KHU",))

def tao_luot_gui_db(thong_tin_lg):
    #Chèn 1 lượt gửi xe mới vào bảng LuotGui gồm 9 cột
    sql = """
        INSERT INTO "LuotGui" (
            "MaLG", "MaXe", "MaKV", "MaDG",
            "ThuTuViTri", "SoTienThu", "ThoiGianVao",
            "ThoiGianRa", "TrangThai"
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    tham_so = (
        thong_tin_lg["MaLG"],
        thong_tin_lg["MaXe"],
        thong_tin_lg.get("MaKV"),
        thong_tin_lg.get("MaDG"),
        thong_tin_lg.get("ThuTuViTri"),
        thong_tin_lg.get("SoTienThu", 0), #SoTienThu mặc định 0 nếu chưa truyền
        thong_tin_lg["ThoiGianVao"],
        thong_tin_lg.get("ThoiGianRa"),
        thong_tin_lg.get("TrangThai", "CHO_CHON_KHU"), #TrangThai mặc định "CHO_CHON_KHU"
    )
    ket_qua = thuc_thi_ghi(sql, tham_so)
    if ket_qua:
        return {
            "MaLG": thong_tin_lg["MaLG"],
            "MaXe": thong_tin_lg["MaXe"],
            "MaKV": thong_tin_lg.get("MaKV"),
            "MaDG": thong_tin_lg.get("MaDG"),
            "ThuTuViTri": thong_tin_lg.get("ThuTuViTri"),
            "SoTienThu": thong_tin_lg.get("SoTienThu", 0),
            "ThoiGianVao": thong_tin_lg["ThoiGianVao"],
            "ThoiGianRa": thong_tin_lg.get("ThoiGianRa"),
            "TrangThai": thong_tin_lg.get("TrangThai", "CHO_CHON_KHU"),
        }
    return None

#Khi nhân viên tuần tra chọn xong khu cho xe, hàm này cập nhật 3 cột MaKV, ThuTuViTri và TrangThai cho đúng lượt gửi ma_lg
def gan_khu_va_thu_tu_luot_gui(ma_lg, ma_kv, thu_tu_vi_tri, trang_thai):
    sql = """
        UPDATE "LuotGui"
        SET "MaKV" = %s,
            "ThuTuViTri" = %s,
            "TrangThai" = %s
        WHERE "MaLG" = %s
    """
    tham_so = (ma_kv, thu_tu_vi_tri, trang_thai, ma_lg)
    return thuc_thi_ghi(sql, tham_so)

def tim_luot_gui_theo_bien_so_gan_dung(tu_khoa_bien_so, ma_kv=None):
    mau_tim = "%" + tu_khoa_bien_so + "%" #Ghép dấu % ở đầu và cuối để tìm biển số có chứa chuỗi từ khóa ở bất kỳ vị trí nào
    if ma_kv is None: #Nếu không chọn lọc theo khu cụ thể thì tìm tất cả xe đang gửi có biển số khớp mau_tim
        sql = """
            SELECT lg."MaLG", lg."MaXe", lg."MaKV", lg."ThuTuViTri",
                   lg."ThoiGianVao", lg."TrangThai",
                   x."BienSo", x."LoaiXe",
                   kv."TenKV", kv."MaTang", kv."SucChua",
                   t."TenTang"
            FROM "LuotGui" lg
            JOIN "Xe" x ON lg."MaXe" = x."MaXe"
            LEFT JOIN "KhuVuc" kv ON lg."MaKV" = kv."MaKV"
            LEFT JOIN "Tang" t ON kv."MaTang" = t."MaTang"
            WHERE x."BienSo" ILIKE %s
              AND lg."TrangThai" = %s
            ORDER BY lg."ThuTuViTri" ASC
        """
        return lay_nhieu_dong(sql, (mau_tim, "DA_XEP_KHU"))

    sql = """
        SELECT lg."MaLG", lg."MaXe", lg."MaKV", lg."ThuTuViTri",
               lg."ThoiGianVao", lg."TrangThai",
               x."BienSo", x."LoaiXe",
               kv."TenKV", kv."MaTang", kv."SucChua",
               t."TenTang"
        FROM "LuotGui" lg
        JOIN "Xe" x ON lg."MaXe" = x."MaXe"
        LEFT JOIN "KhuVuc" kv ON lg."MaKV" = kv."MaKV"
        LEFT JOIN "Tang" t ON kv."MaTang" = t."MaTang"
        WHERE x."BienSo" ILIKE %s
          AND lg."MaKV" = %s
          AND lg."TrangThai" = %s
        ORDER BY lg."ThuTuViTri" ASC
    """
    return lay_nhieu_dong(sql, (mau_tim, ma_kv, "DA_XEP_KHU"))
def lay_luot_gui_dang_gui_theo_xe(ma_xe):
    #Tìm lượt gửi chưa kết thúc (CHO_CHON_KHU hoặc DA_XEP_KHU) của một chiếc xe ma_xe
    sql = """
        SELECT "MaLG", "MaXe", "MaKV", "MaDG",
               "ThuTuViTri", "SoTienThu", "ThoiGianVao",
               "ThoiGianRa", "TrangThai"
        FROM "LuotGui"
        WHERE "MaXe" = %s
          AND "TrangThai" IN (%s, %s)
        ORDER BY "ThoiGianVao" DESC
        LIMIT 1
    """
    return lay_mot_dong(sql, (ma_xe, "CHO_CHON_KHU", "DA_XEP_KHU"))

def xoa_luot_gui_db(ma_lg):
    #Xóa 1 lượt gửi theo ma_lg khỏi bảng LuotGui
    sql = """
        DELETE FROM "LuotGui"
        WHERE "MaLG" = %s
    """
    return thuc_thi_ghi(sql, (ma_lg,))

def cap_nhat_xe_ra_db(ma_lg, thoi_gian_ra, so_tien_thu, trang_thai="DA_RA"):
    #Cập nhật giờ xe ra (ThoiGianRa), số tiền đã thu (SoTienThu) và chuyển chuyển TrangThai thành DA_RA cho lượt gửi ma_lg
    sql = """
        UPDATE "LuotGui"
        SET "ThoiGianRa" = %s,
            "SoTienThu" = %s,
            "TrangThai" = %s
        WHERE "MaLG" = %s
    """
    tham_so = (thoi_gian_ra, so_tien_thu, trang_thai, ma_lg)
    return thuc_thi_ghi(sql, tham_so)