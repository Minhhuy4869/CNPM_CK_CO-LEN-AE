import argparse
import csv
import os
import re

BANG_KY_TU_MAC_DINH = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def chuan_hoa_nhan(chuoi_nhan, doi_d_thanh_d_thuong=False):
    """Chuẩn hóa nhãn biển số: viết hoa, bỏ ký tự phân cách."""
    if chuoi_nhan is None:
        return ""
    ket_qua = re.sub(r"[^0-9A-ZĐ]", "", str(chuoi_nhan).upper())
    if doi_d_thanh_d_thuong:
        ket_qua = ket_qua.replace("Đ", "D")
    return ket_qua


def doc_bang_ky_tu(duong_dan_charset=None, co_chu_d=True):
    """Đọc bảng ký tự từ file; nếu chưa có thì dùng bộ mặc định."""
    if duong_dan_charset and os.path.isfile(duong_dan_charset):
        danh_sach = []
        with open(duong_dan_charset, "r", encoding="utf-8") as f:
            for dong in f:
                ky_tu = dong.strip("\r\n")
                if ky_tu and ky_tu not in danh_sach:
                    danh_sach.append(ky_tu)
        if danh_sach:
            return "".join(danh_sach)

    bang = BANG_KY_TU_MAC_DINH
    if co_chu_d and "Đ" not in bang:
        bang += "Đ"
    return bang


def tach_dong_nhan(dong_text):
    """Tách 1 dòng nhãn thành (duong_dan_anh, nhan_bien_so)."""
    dong = dong_text.strip()
    if not dong:
        return "", ""

    if "\t" in dong:
        anh, nhan = dong.split("\t", 1)
        return anh.strip(), nhan.strip()

    dong_thuong = dong.lower()
    for duoi in (".jpg", ".jpeg", ".png", ".bmp", ".webp"):
        vi_tri = dong_thuong.find(duoi)
        if vi_tri != -1:
            ket_thuc = vi_tri + len(duoi)
            return dong[:ket_thuc].strip(), dong[ket_thuc:].strip()

    return "", ""


def _giai_quyet_duong_dan_anh(duong_dan_anh, thu_muc_goc_anh):
    if os.path.isabs(duong_dan_anh):
        return os.path.normpath(duong_dan_anh)

    ung_vien = [
        os.path.normpath(os.path.join(thu_muc_goc_anh, duong_dan_anh)),
        os.path.normpath(os.path.join(thu_muc_goc_anh, "imgs", duong_dan_anh)),
    ]
    if duong_dan_anh.startswith("imgs/"):
        ung_vien.append(os.path.normpath(os.path.join(thu_muc_goc_anh, duong_dan_anh[5:])))

    for p in ung_vien:
        if os.path.isfile(p):
            return p
    return ung_vien[0]


def doc_danh_sach_mau(duong_dan_txt, thu_muc_goc_anh, giu_chu_d=True):
    """Đọc train.txt / val.txt và trả về (duong_dan_anh, nhan_chuan, ly_do_loai)."""
    cac_mau = []
    if not os.path.isfile(duong_dan_txt):
        return cac_mau

    with open(duong_dan_txt, "r", encoding="utf-8") as f:
        for dong in f:
            duong_dan_anh, nhan_tho = tach_dong_nhan(dong)
            if not duong_dan_anh or not nhan_tho:
                continue

            duong_dan_day_du = _giai_quyet_duong_dan_anh(duong_dan_anh, thu_muc_goc_anh)
            if not os.path.isfile(duong_dan_day_du):
                continue

            nhan_chuan = chuan_hoa_nhan(nhan_tho, doi_d_thanh_d_thuong=not giu_chu_d)
            if nhan_chuan:
                cac_mau.append((duong_dan_day_du, nhan_chuan))

    return cac_mau


def xuat_csv_fast_plate(cac_mau, duong_dan_csv):
    os.makedirs(os.path.dirname(duong_dan_csv) or ".", exist_ok=True)
    with open(duong_dan_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["image_path", "plate_number"])
        for anh_path, nhan in cac_mau:
            writer.writerow([anh_path, nhan])


def ghi_plate_config_yaml(duong_dan_yaml, alphabet, max_plate_slots, img_height=64, img_width=128):
    os.makedirs(os.path.dirname(duong_dan_yaml) or ".", exist_ok=True)
    pad_char = "_"
    alphabet_sach = "".join(dict.fromkeys(alphabet.replace(pad_char, ""))) + pad_char
    noi_dung = (
        f"max_plate_slots: {int(max_plate_slots)}\n"
        f'alphabet: "{alphabet_sach}"\n'
        f'pad_char: "{pad_char}"\n'
        f"img_height: {int(img_height)}\n"
        f"img_width: {int(img_width)}\n"
    )
    with open(duong_dan_yaml, "w", encoding="utf-8") as f:
        f.write(noi_dung)


def chuan_bi_du_lieu_fast_plate(
    train_txt,
    val_txt,
    img_root,
    out_dir,
    charset_file=None,
    giu_chu_d=True,
    img_height=64,
    img_width=128,
    max_slots_override=None,
):
    mau_train = doc_danh_sach_mau(train_txt, img_root, giu_chu_d=giu_chu_d)
    mau_val = doc_danh_sach_mau(val_txt, img_root, giu_chu_d=giu_chu_d)

    train_csv = os.path.join(out_dir, "train.csv")
    val_csv = os.path.join(out_dir, "val.csv")
    config_yaml = os.path.join(out_dir, "plate_config.yaml")

    xuat_csv_fast_plate(mau_train, train_csv)
    xuat_csv_fast_plate(mau_val, val_csv)

    bang_ky_tu = doc_bang_ky_tu(charset_file, co_chu_d=giu_chu_d)
    ky_tu_tu_nhan = "".join(sorted({c for _, lbl in (mau_train + mau_val) for c in lbl}))
    alphabet = "".join(dict.fromkeys(bang_ky_tu + ky_tu_tu_nhan))

    do_dai_thuc_te = max([len(lbl) for _, lbl in (mau_train + mau_val)] + [1])
    do_dai_max = int(max_slots_override) if max_slots_override else do_dai_thuc_te
    if do_dai_max < do_dai_thuc_te:
        raise ValueError(
            f"max_plate_slots ({do_dai_max}) nhỏ hơn độ dài nhãn lớn nhất ({do_dai_thuc_te})."
        )

    ghi_plate_config_yaml(
        config_yaml,
        alphabet=alphabet,
        max_plate_slots=do_dai_max,
        img_height=img_height,
        img_width=img_width,
    )

    return {
        "train_csv": train_csv,
        "val_csv": val_csv,
        "plate_config": config_yaml,
        "train_count": len(mau_train),
        "val_count": len(mau_val),
        "max_label_len": do_dai_thuc_te,
        "max_plate_slots": do_dai_max,
        "alphabet": alphabet,
    }


def main():
    parser = argparse.ArgumentParser(description="Chuyển labels/train.txt & val.txt sang format fast-plate-ocr.")
    parser.add_argument("--train-txt", default="labels/train.txt")
    parser.add_argument("--val-txt", default="labels/val.txt")
    parser.add_argument("--img-root", default=".")
    parser.add_argument("--out-dir", default="outputs/fast_plate_data")
    parser.add_argument("--charset-file", default=None)
    parser.add_argument("--img-height", type=int, default=64)
    parser.add_argument("--img-width", type=int, default=128)
    parser.add_argument("--max-slots", type=int, default=0, help="0 = tự lấy theo độ dài nhãn lớn nhất.")
    parser.add_argument("--bo-chu-d", action="store_true")
    args = parser.parse_args()

    info = chuan_bi_du_lieu_fast_plate(
        train_txt=args.train_txt,
        val_txt=args.val_txt,
        img_root=args.img_root,
        out_dir=args.out_dir,
        charset_file=args.charset_file,
        giu_chu_d=not args.bo_chu_d,
        img_height=args.img_height,
        img_width=args.img_width,
        max_slots_override=args.max_slots or None,
    )
    print("Đã xuất dữ liệu fast-plate-ocr:", info)


if __name__ == "__main__":
    main()