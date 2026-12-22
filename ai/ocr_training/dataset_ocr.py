import argparse
import os
import re

BANG_KY_TU_MAC_DINH = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZĐ"


def chuan_hoa_nhan(chuoi_nhan, doi_d_thanh_d_thuong=False):
    if not chuoi_nhan:
        return ""
    ket_qua = re.sub(r"[^0-9A-ZĐ]", "", str(chuoi_nhan).upper())
    if doi_d_thanh_d_thuong:
        ket_qua = ket_qua.replace("Đ", "D")
    return ket_qua


def tach_dong_nhan(dong_text):
    dong = dong_text.strip()
    if not dong:
        return "", ""

    if "\t" in dong:
        phan = dong.split("\t", 1)
        return phan[0].strip(), phan[1].strip()

    dong_thuong = dong.lower()
    for duoi in (".jpg", ".jpeg", ".png", ".bmp", ".webp"):
        vi_tri = dong_thuong.find(duoi)
        if vi_tri != -1:
            ket_thuc = vi_tri + len(duoi)
            return dong[:ket_thuc].strip(), dong[ket_thuc:].strip()

    return "", ""


def tim_duong_dan_anh(duong_dan_anh, thu_muc_goc_anh):
    if os.path.isabs(duong_dan_anh):
        return os.path.normpath(duong_dan_anh)

    ung_vien = [
        os.path.normpath(os.path.join(thu_muc_goc_anh, duong_dan_anh)),
        os.path.normpath(os.path.join(thu_muc_goc_anh, "imgs", duong_dan_anh)),
    ]
    if duong_dan_anh.startswith("imgs/"):
        ung_vien.append(os.path.normpath(os.path.join(thu_muc_goc_anh, duong_dan_anh[5:])))

    for duong_dan in ung_vien:
        if os.path.isfile(duong_dan):
            return duong_dan
    return ung_vien[0]


def doc_danh_sach_mau(duong_dan_txt, thu_muc_goc_anh, giu_chu_d=True):
    cac_mau = []
    if not os.path.isfile(duong_dan_txt):
        return cac_mau

    with open(duong_dan_txt, "r", encoding="utf-8") as f:
        for dong in f:
            duong_dan_anh, nhan_tho = tach_dong_nhan(dong)
            if not duong_dan_anh or not nhan_tho:
                continue

            duong_dan_day_du = tim_duong_dan_anh(duong_dan_anh, thu_muc_goc_anh)
            if not os.path.isfile(duong_dan_day_du):
                continue

            nhan_chuan = chuan_hoa_nhan(nhan_tho, doi_d_thanh_d_thuong=not giu_chu_d)
            if nhan_chuan:
                cac_mau.append((duong_dan_day_du, nhan_chuan))

    return cac_mau


def ghi_file_nhan_paddle(cac_mau, duong_dan_file):
    thu_muc = os.path.dirname(duong_dan_file)
    if thu_muc:
        os.makedirs(thu_muc, exist_ok=True)

    with open(duong_dan_file, "w", encoding="utf-8") as f:
        for anh_path, nhan in cac_mau:
            f.write(f"{anh_path}\t{nhan}\n")


def ghi_tu_dien_ky_tu(cac_mau_train, cac_mau_val, duong_dan_dict, giu_chu_d=True):
    tap_ky_tu = set(BANG_KY_TU_MAC_DINH)
    if not giu_chu_d:
        tap_ky_tu.discard("Đ")

    for _, nhan in cac_mau_train + cac_mau_val:
        for ky_tu in nhan:
            tap_ky_tu.add(ky_tu)

    danh_sach_ky_tu = sorted(tap_ky_tu)
    thu_muc = os.path.dirname(duong_dan_dict)
    if thu_muc:
        os.makedirs(thu_muc, exist_ok=True)

    with open(duong_dan_dict, "w", encoding="utf-8") as f:
        for ky_tu in danh_sach_ky_tu:
            f.write(f"{ky_tu}\n")

    return danh_sach_ky_tu


def chuan_bi_du_lieu_paddle(train_txt, val_txt, img_root, out_dir, giu_chu_d=True):
    mau_train = doc_danh_sach_mau(train_txt, img_root, giu_chu_d=giu_chu_d)
    mau_val = doc_danh_sach_mau(val_txt, img_root, giu_chu_d=giu_chu_d)

    train_label_path = os.path.join(out_dir, "rec_gt_train.txt")
    val_label_path = os.path.join(out_dir, "rec_gt_val.txt")
    dict_path = os.path.join(out_dir, "dict_bien_so.txt")

    ghi_file_nhan_paddle(mau_train, train_label_path)
    ghi_file_nhan_paddle(mau_val, val_label_path)
    bang_ky_tu = ghi_tu_dien_ky_tu(mau_train, mau_val, dict_path, giu_chu_d=giu_chu_d)

    return {
        "train_label": train_label_path,
        "val_label": val_label_path,
        "dict_file": dict_path,
        "train_count": len(mau_train),
        "val_count": len(mau_val),
        "num_chars": len(bang_ky_tu),
    }


def main():
    parser = argparse.ArgumentParser(description="Chuyển train.txt & val.txt sang định dạng PaddleOCR rec.")
    parser.add_argument("--train-txt", default="ocr_data/labels/train.txt")
    parser.add_argument("--val-txt", default="ocr_data/labels/val.txt")
    parser.add_argument("--img-root", default="ocr_data")
    parser.add_argument("--out-dir", default="outputs/paddle_ocr_data")
    parser.add_argument("--bo-chu-d", action="store_true")
    args = parser.parse_args()

    thong_tin = chuan_bi_du_lieu_paddle(
        train_txt=args.train_txt,
        val_txt=args.val_txt,
        img_root=args.img_root,
        out_dir=args.out_dir,
        giu_chu_d=not args.bo_chu_d,
    )
    print("Đã xuất dữ liệu PaddleOCR:", thong_tin)


if __name__ == "__main__":
    main()
