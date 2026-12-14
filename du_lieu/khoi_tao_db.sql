--1. Bảng Nhân viên
CREATE TABLE IF NOT EXISTS "NhanVien" (
    "MaNV"      VARCHAR(20)  PRIMARY KEY,
    "HoTen"     VARCHAR(100) NOT NULL,
    "SDT"       VARCHAR(20),
    "TaiKhoan"  VARCHAR(50)  NOT NULL UNIQUE,
    "MatKhau"   VARCHAR(255) NOT NULL,
    "VaiTro"    VARCHAR(30)  NOT NULL
        CHECK ("VaiTro" IN ('QUAN_LY', 'NHAN_VIEN_TRUC', 'NHAN_VIEN_TUAN'))
);

-- 2. Bảng Tầng
CREATE TABLE IF NOT EXISTS "Tang" (
    "MaTang"    VARCHAR(20)  PRIMARY KEY,
    "TenTang"   VARCHAR(100) NOT NULL,
    "TrangThai" VARCHAR(20)  NOT NULL DEFAULT 'CON_CHO'
        CHECK ("TrangThai" IN ('CON_CHO', 'DAY', 'DONG_CUA'))
);

-- 3. Bảng Phân công tầng phụ trách
CREATE TABLE IF NOT EXISTS "PhanCong" (
    "MaPC"        VARCHAR(30) PRIMARY KEY,
    "MaNV"        VARCHAR(20) NOT NULL REFERENCES "NhanVien"("MaNV") ON DELETE CASCADE,
    "MaTang"      VARCHAR(20) NOT NULL REFERENCES "Tang"("MaTang")   ON DELETE CASCADE,
    "NgayBatDau"  DATE        NOT NULL,
    "NgayKetThuc" DATE
);

-- 4. Bảng Khu vực đậu xe
CREATE TABLE IF NOT EXISTS "KhuVuc" (
    "MaKV"           VARCHAR(20)  PRIMARY KEY,
    "MaTang"         VARCHAR(20)  NOT NULL REFERENCES "Tang"("MaTang") ON DELETE CASCADE,
    "TenKV"          VARCHAR(100) NOT NULL,
    "SucChua"        INTEGER      NOT NULL CHECK ("SucChua" > 0),
    "SoLuongHienTai" INTEGER      NOT NULL DEFAULT 0 CHECK ("SoLuongHienTai" >= 0),
    "TrangThai"      VARCHAR(20)  NOT NULL DEFAULT 'CON_CHO'
        CHECK ("TrangThai" IN ('CON_CHO', 'DAY', 'DONG_CUA'))
);

-- 5. Bảng Xe
CREATE TABLE IF NOT EXISTS "Xe" (
    "MaXe"    VARCHAR(30) PRIMARY KEY,
    "BienSo"  VARCHAR(30) NOT NULL UNIQUE,
    "LoaiXe"  VARCHAR(20) NOT NULL
        CHECK ("LoaiXe" IN ('O_TO', 'XE_MAY', 'XE_DIEN'))
);

-- 6. Bảng Đơn giá theo ngày
CREATE TABLE IF NOT EXISTS "DonGia" (
    "MaDG"       VARCHAR(20)    PRIMARY KEY,
    "LoaiXe"     VARCHAR(20)    NOT NULL
        CHECK ("LoaiXe" IN ('O_TO', 'XE_MAY', 'XE_DIEN')),
    "DonViTinh"  VARCHAR(30)    NOT NULL DEFAULT '1 ngày',
    "MucGia"     NUMERIC(12, 2) NOT NULL CHECK ("MucGia" >= 0),
    "NgayApDung" DATE           NOT NULL DEFAULT CURRENT_DATE
);

-- 7. Bảng Lượt gửi xe
CREATE TABLE IF NOT EXISTS "LuotGui" (
    "MaLG"        VARCHAR(30)    PRIMARY KEY,
    "MaXe"        VARCHAR(30)    NOT NULL REFERENCES "Xe"("MaXe")       ON DELETE CASCADE,
    "MaKV"        VARCHAR(20)             REFERENCES "KhuVuc"("MaKV")   ON DELETE SET NULL,
    "MaDG"        VARCHAR(20)             REFERENCES "DonGia"("MaDG")   ON DELETE SET NULL,
    "ThuTuViTri"  INTEGER,
    "SoTienThu"   NUMERIC(12, 2) NOT NULL DEFAULT 0 CHECK ("SoTienThu" >= 0),
    "ThoiGianVao" TIMESTAMP      NOT NULL,
    "ThoiGianRa"  TIMESTAMP,
    "TrangThai"   VARCHAR(20)    NOT NULL DEFAULT 'CHO_CHON_KHU'
        CHECK ("TrangThai" IN ('CHO_CHON_KHU', 'DA_XEP_KHU', 'DA_RA'))
);

-- Index hỗ trợ tra cứu nhanh
CREATE INDEX IF NOT EXISTS idx_luotgui_trangthai ON "LuotGui" ("TrangThai");
CREATE INDEX IF NOT EXISTS idx_luotgui_makv      ON "LuotGui" ("MaKV");
CREATE INDEX IF NOT EXISTS idx_luotgui_vao       ON "LuotGui" ("ThoiGianVao");
CREATE INDEX IF NOT EXISTS idx_phancong_manv     ON "PhanCong" ("MaNV");

-- ============================================================================
-- DỮ LIỆU MẪU BAN ĐẦU (Idempotent — chạy lại nhiều lần không bị trùng)
-- ============================================================================

INSERT INTO "Tang" ("MaTang", "TenTang", "TrangThai") VALUES
    ('TA', 'Tầng A', 'CON_CHO'),
    ('TB', 'Tầng B', 'CON_CHO'),
    ('TC', 'Tầng C', 'CON_CHO'),
    ('NT', 'Ngoài trời', 'CON_CHO')
ON CONFLICT ("MaTang") DO NOTHING;

INSERT INTO "KhuVuc" ("MaKV", "MaTang", "TenKV", "SucChua", "SoLuongHienTai", "TrangThai") VALUES
    ('A-01', 'TA', 'Khu A1', 12, 1, 'CON_CHO'),
    ('A-02', 'TA', 'Khu A2', 12, 0, 'CON_CHO'),
    ('A-03', 'TA', 'Khu A3', 12, 0, 'CON_CHO'),
    ('A-04', 'TA', 'Khu A4', 12, 0, 'CON_CHO'),
    ('B-01', 'TB', 'Khu B1', 50, 3, 'CON_CHO'),
    ('B-02', 'TB', 'Khu B2', 40, 0, 'CON_CHO'),
    ('B-03', 'TB', 'Khu B3', 30, 30, 'DAY'),
    ('B-04', 'TB', 'Khu B4', 35, 0, 'CON_CHO'),
    ('B-05', 'TB', 'Khu B5', 45, 0, 'CON_CHO'),
    ('B-06', 'TB', 'Khu B6', 20, 0, 'DONG_CUA'),
    ('C-01', 'TC', 'Khu C1', 40, 0, 'CON_CHO'),
    ('NT-01', 'NT', 'Khu Ngoài trời 1', 90, 0, 'CON_CHO')
ON CONFLICT ("MaKV") DO NOTHING;

UPDATE "Tang"
SET "TenTang" = CASE "MaTang"
    WHEN 'TA' THEN 'Tầng A'
    WHEN 'TB' THEN 'Tầng B'
    WHEN 'TC' THEN 'Tầng C'
    WHEN 'NT' THEN 'Ngoài trời'
END
WHERE "MaTang" IN ('TA', 'TB', 'TC', 'NT')
  AND "TenTang" LIKE '%?%';

UPDATE "KhuVuc"
SET "TenKV" = 'Khu Ngoài trời 1'
WHERE "MaKV" = 'NT-01'
  AND "TenKV" LIKE '%?%';

INSERT INTO "NhanVien" ("MaNV", "HoTen", "SDT", "TaiKhoan", "MatKhau", "VaiTro") VALUES
    ('QL001', 'Trần Hoàng Hiện', '0903 456 789', 'quanly',       '123456', 'QUAN_LY'),
    ('NV001', 'Trần Thời An',    '0901 234 567', 'TranThoiAnNV', '123456', 'NHAN_VIEN_TRUC'),
    ('NV002', 'Phạm Hoài Bảo',   '0902 345 678', 'bao.ph',       '123456', 'NHAN_VIEN_TUAN'),
    ('NV003', 'Phạm Thị Chi',    '0904 567 890', 'chi.pt',       '123456', 'NHAN_VIEN_TRUC'),
    ('NV004', 'Đặng Quốc Dũng',  '0905 678 901', 'dung.dq',      '123456', 'NHAN_VIEN_TUAN')
ON CONFLICT ("MaNV") DO NOTHING;

INSERT INTO "PhanCong" ("MaPC", "MaNV", "MaTang", "NgayBatDau", "NgayKetThuc") VALUES
    ('PC001', 'QL001', 'TA', '2026-01-01', NULL),
    ('PC002', 'NV001', 'TB', '2026-01-01', NULL),
    ('PC003', 'NV002', 'TB', '2026-01-01', NULL),
    ('PC004', 'NV003', 'TA', '2026-01-01', NULL),
    ('PC005', 'NV004', 'TA', '2026-01-01', NULL)
ON CONFLICT ("MaPC") DO NOTHING;

INSERT INTO "DonGia" ("MaDG", "LoaiXe", "DonViTinh", "MucGia", "NgayApDung") VALUES
    ('DG_OTO', 'O_TO',    '1 ngày', 30000, '2026-01-01'),
    ('DG_XM',  'XE_MAY',  '1 ngày',  5000, '2026-01-01'),
    ('DG_XDD', 'XE_DIEN', '1 ngày',  3000, '2026-01-01')
ON CONFLICT ("MaDG") DO NOTHING;

INSERT INTO "Xe" ("MaXe", "BienSo", "LoaiXe") VALUES
    ('XE001', '51H-123.45',  'O_TO'),
    ('XE002', '51H-678.90',  'O_TO'),
    ('XE003', '51H-445.12',  'O_TO'),
    ('XE004', '63-B9 999.99','XE_MAY')
ON CONFLICT ("MaXe") DO NOTHING;

INSERT INTO "LuotGui" ("MaLG", "MaXe", "MaKV", "MaDG", "ThuTuViTri", "SoTienThu", "ThoiGianVao", "ThoiGianRa", "TrangThai") VALUES
    ('LG1001', 'XE001', 'B-01', 'DG_OTO', 11, 30000, CURRENT_DATE + TIME '08:00:00', NULL, 'DA_XEP_KHU'),
    ('LG1002', 'XE002', 'B-01', 'DG_OTO',  6, 30000, CURRENT_DATE + TIME '08:25:00', NULL, 'DA_XEP_KHU'),
    ('LG1003', 'XE003', 'B-01', 'DG_OTO', 29, 30000, CURRENT_DATE + TIME '09:10:00', NULL, 'DA_XEP_KHU'),
    ('LG1004', 'XE004', 'A-01', 'DG_XM',   4,  5000, CURRENT_DATE + TIME '09:45:00', NULL, 'DA_XEP_KHU')
ON CONFLICT ("MaLG") DO NOTHING;
