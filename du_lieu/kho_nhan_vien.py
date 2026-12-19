from du_lieu.ket_noi_db import lay_mot_dong, lay_nhieu_dong, mo_ket_noi_db, thuc_thi_ghi

def tim_nhan_vien_theo_tai_khoan(tai_khoan):
    #Chỉ lấy đúng 6 cột này từ bảng NhanVien, where là điều kiện lọc, limit 1 là chỉ lấy tối đa 1 dòng đầu tiên tìm được
    sql = """
        SELECT "MaNV", "HoTen", "SDT", "TaiKhoan", "MatKhau", "VaiTro"
        FROM "NhanVien"
        WHERE "TaiKhoan" = %s
        LIMIT 1
    """
    return lay_mot_dong(sql, (tai_khoan,))
def lay_tat_ca_nhan_vien(): #không có tham số đầu vào vì lấy toàn bộ danh sách nhân viên
    sql = """
        SELECT "MaNV", "HoTen", "SDT", "TaiKhoan", "VaiTro"
        FROM "NhanVien"
        ORDER BY "MaNV" ASC
    """
    #order by là sắp xếp danh sách tăng dần theo mã nv
    return lay_nhieu_dong(sql) #trả về list[dict]

def tao_nhan_vien_db(thong_tin_nv): #thong_tin_nv là một dict
    # thêm 1 dòng mới vào bảng NhanVien với 6 giá trị
    sql = """
        INSERT INTO "NhanVien" ("MaNV", "HoTen", "SDT", "TaiKhoan", "MatKhau", "VaiTro")
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    #gom thành một tuple
    tham_so = (
        thong_tin_nv["MaNV"],
        thong_tin_nv["HoTen"],
        thong_tin_nv["SDT"],
        thong_tin_nv["TaiKhoan"],
        thong_tin_nv["MatKhau"],
        thong_tin_nv["VaiTro"],
    )
    return thuc_thi_ghi(sql, tham_so)
def sua_nhan_vien_db(ma_nv, thong_tin_nv):
    # Cập nhật 5 cột thông tin cho đúng dòng có MaNV bằng ma_nv
    sql = """
        UPDATE "NhanVien"
        SET "HoTen" = %s,
            "SDT" = %s,
            "TaiKhoan" = %s,
            "MatKhau" = COALESCE(%s, "MatKhau"),
            "VaiTro" = %s
        WHERE "MaNV" = %s
    """
    tham_so = (
        thong_tin_nv["HoTen"],
        thong_tin_nv["SDT"],
        thong_tin_nv["TaiKhoan"],
        thong_tin_nv["MatKhau"],
        thong_tin_nv["VaiTro"],
        ma_nv,
    )
    return thuc_thi_ghi(sql, tham_so) #trả về true hoặc false

def xoa_nhan_vien_db(ma_nv):
    #Xóa dòng nhân viên có mã trùng với ma_nv
    sql = """
        DELETE FROM "NhanVien"
        WHERE "MaNV" = %s
    """
    return thuc_thi_ghi(sql, (ma_nv,))

def lay_phan_cong_theo_nv(ma_nv):
    #Đọc bảng PhanCong để lấy tầng phụ trách của 1 nhân viên theo MaNV, sắp xếp giảm dần theo ngày bắt đầu
    sql = """
        SELECT "MaPC", "MaNV", "MaTang", "NgayBatDau", "NgayKetThuc"
        FROM "PhanCong"
        WHERE "MaNV" = %s
        ORDER BY
            CASE
                WHEN "NgayBatDau" <= CURRENT_DATE
                 AND ("NgayKetThuc" IS NULL OR "NgayKetThuc" >= CURRENT_DATE)
                THEN 0
                ELSE 1
            END,
            "NgayBatDau" DESC,
            "MaPC" DESC
    """
    return lay_nhieu_dong(sql, (ma_nv,))

def luu_phan_cong_tang(thong_tin_pc): # thong_tin_pc là dict chứa thông tin 1 lần phân công
    sql = """
        INSERT INTO "PhanCong" ("MaPC", "MaNV", "MaTang", "NgayBatDau", "NgayKetThuc")
        VALUES (%s, %s, %s, %s, %s)
    """
    tham_so = (
        thong_tin_pc["MaPC"],
        thong_tin_pc["MaNV"],
        thong_tin_pc["MaTang"],
        thong_tin_pc["NgayBatDau"],
        thong_tin_pc["NgayKetThuc"],
    )
    return thuc_thi_ghi(sql, tham_so)

def cap_nhat_phan_cong_tang_db(ma_nv, ma_tang, ma_pc_moi, ngay_bat_dau):
    ket_noi = None
    con_tro = None
    try:
        ket_noi = mo_ket_noi_db()
        con_tro = ket_noi.cursor()
        con_tro.execute(
            """
            SELECT "MaPC", "NgayBatDau"
            FROM "PhanCong"
            WHERE "MaNV" = %s
              AND "NgayBatDau" = %s
              AND ("NgayKetThuc" IS NULL OR "NgayKetThuc" >= %s)
            ORDER BY "NgayBatDau" DESC, "MaPC" DESC
            FOR UPDATE
            """,
            (ma_nv, ngay_bat_dau, ngay_bat_dau),
        )
        phan_cong_trong_ngay = con_tro.fetchall()

        con_tro.execute(
            """
            UPDATE "PhanCong"
            SET "NgayKetThuc" = %s - 1
            WHERE "MaNV" = %s
              AND "NgayBatDau" < %s
              AND ("NgayKetThuc" IS NULL OR "NgayKetThuc" >= %s)
            """,
            (ngay_bat_dau, ma_nv, ngay_bat_dau, ngay_bat_dau),
        )

        if phan_cong_trong_ngay:
            ma_pc_giu = phan_cong_trong_ngay[0][0]
            ma_pc_trung = [row[0] for row in phan_cong_trong_ngay[1:]]
            con_tro.execute(
                """
                UPDATE "PhanCong"
                SET "MaTang" = %s, "NgayKetThuc" = NULL
                WHERE "MaPC" = %s
                """,
                (ma_tang, ma_pc_giu),
            )
            if ma_pc_trung:
                con_tro.execute(
                    'DELETE FROM "PhanCong" WHERE "MaPC" = ANY(%s)',
                    (ma_pc_trung,),
                )
        else:
            con_tro.execute(
                """
                INSERT INTO "PhanCong" ("MaPC", "MaNV", "MaTang", "NgayBatDau", "NgayKetThuc")
                VALUES (%s, %s, %s, %s, NULL)
                """,
                (ma_pc_moi, ma_nv, ma_tang, ngay_bat_dau),
            )

        ket_noi.commit()
        return True
    except Exception as loi:
        print("Loi cap_nhat_phan_cong_tang_db:", loi)
        if ket_noi is not None:
            ket_noi.rollback()
        return False
    finally:
        if con_tro is not None:
            con_tro.close()
        if ket_noi is not None:
            ket_noi.close()