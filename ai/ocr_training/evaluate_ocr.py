import argparse
import csv
import json
import os
import torch
from torch.utils.data import DataLoader

from ai.ocr_training.dataset_ocr import (
    DatasetBienSoOCR,
    doc_bang_ky_tu,
    gop_batch_ocr,
)
from ai.ocr_training.train_ocr import (
    MoHinhCRNN,
    giai_ma_ctc_tham_lam,
    tao_idx_to_char,
)


def khoang_cach_levenshtein(chuoi_a, chuoi_b):
    """Tính khoảng cách chỉnh sửa ký tự giữa 2 chuỗi bằng bảng DP đơn giản."""
    m = len(chuoi_a)
    n = len(chuoi_b)

    dp = []
    for i in range(m + 1):
        hang = [0] * (n + 1)
        dp.append(hang)

    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            chi_phi = 0 if chuoi_a[i - 1] == chuoi_b[j - 1] else 1
            xoa = dp[i - 1][j] + 1
            chen = dp[i][j - 1] + 1
            thay = dp[i - 1][j - 1] + chi_phi
            dp[i][j] = min(xoa, chen, thay)

    return dp[m][n]


def parse_args():
    parser = argparse.ArgumentParser(description="Đánh giá mô hình CRNN + CTC trên tập val.")
    parser.add_argument("--checkpoint", default="models/ocr/best_crnn.pt")
    parser.add_argument("--val-txt", default="ocr_data/labels/val.txt")
    parser.add_argument("--img-root", default="ocr_data")
    parser.add_argument("--charset-file", default="ocr_data/labels/charset.txt")
    parser.add_argument("--out-dir", default="outputs/ocr_eval")
    parser.add_argument("--batch-size", type=int, default=64)
    return parser.parse_args()


def main():
    args = parse_args()
    os.makedirs(args.out_dir, exist_ok=True)

    thiet_bi = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    checkpoint = torch.load(args.checkpoint, map_location=thiet_bi)

    bang_ky_tu = checkpoint.get("charset") or doc_bang_ky_tu(args.charset_file, co_chu_d=False)
    img_height = int(checkpoint.get("img_height", 32))
    img_width = int(checkpoint.get("img_width", 128))
    idx_to_char = tao_idx_to_char(bang_ky_tu)
    so_lop = len(bang_ky_tu) + 1

    tap_val = DatasetBienSoOCR(
        duong_dan_txt=args.val_txt,
        thu_muc_goc_anh=args.img_root,
        bang_ky_tu=bang_ky_tu,
        chieu_cao=img_height,
        chieu_rong=img_width,
        la_tap_huan_luyen=False,
    )
    loader_val = DataLoader(
        tap_val,
        batch_size=args.batch_size,
        shuffle=False,
        num_workers=0,
        collate_fn=gop_batch_ocr,
    )

    mo_hinh = MoHinhCRNN(so_lop=so_lop, so_kenh_vao=1, hidden_size=256).to(thiet_bi)
    mo_hinh.load_state_dict(checkpoint["model_state_dict"])
    mo_hinh.eval()

    duong_dan_csv = os.path.join(args.out_dir, "val_predictions.csv")
    file_csv = open(duong_dan_csv, "w", newline="", encoding="utf-8")
    ghi_csv = csv.writer(file_csv)
    ghi_csv.writerow(["image_path", "ground_truth", "prediction", "is_exact_match", "edit_distance"])

    tong_mau = 0
    so_dung_tuyet_doi = 0
    tong_ky_tu_gt = 0
    tong_loi_ky_tu = 0

    with torch.no_grad():
        for batch_anh, _, _, chuoi_goc, cac_duong_dan in loader_val:
            batch_anh = batch_anh.to(thiet_bi)
            logits = mo_hinh(batch_anh)
            chuoi_du_doan = giai_ma_ctc_tham_lam(logits, idx_to_char)

            for i in range(len(chuoi_goc)):
                gt = chuoi_goc[i]
                pred = chuoi_du_doan[i]
                path_anh = cac_duong_dan[i]

                kc = khoang_cach_levenshtein(gt, pred)
                dung = (gt == pred)

                tong_mau = tong_mau + 1
                tong_ky_tu_gt = tong_ky_tu_gt + len(gt)
                tong_loi_ky_tu = tong_loi_ky_tu + kc
                if dung:
                    so_dung_tuyet_doi = so_dung_tuyet_doi + 1

                ghi_csv.writerow([path_anh, gt, pred, int(dung), kc])

    file_csv.close()

    exact_acc = (so_dung_tuyet_doi / max(1, tong_mau)) * 100.0
    cer = (tong_loi_ky_tu / max(1, tong_ky_tu_gt)) * 100.0

    ket_qua = {
        "checkpoint": args.checkpoint,
        "total_samples": tong_mau,
        "exact_match_count": so_dung_tuyet_doi,
        "exact_match_accuracy_pct": round(exact_acc, 2),
        "character_error_rate_pct": round(cer, 2),
        "predictions_csv": duong_dan_csv,
    }

    duong_dan_json = os.path.join(args.out_dir, "metrics.json")
    file_json = open(duong_dan_json, "w", encoding="utf-8")
    json.dump(ket_qua, file_json, indent=2, ensure_ascii=False)
    file_json.close()

    print("=== KẾT QUẢ ĐÁNH GIÁ VAL ===")
    print("Tổng số mẫu:", tong_mau)
    print("Đúng tuyệt đối:", so_dung_tuyet_doi, f"({exact_acc:.2f}%)")
    print("CER (tỷ lệ lỗi ký tự):", f"{cer:.2f}%")
    print("Đã lưu chi tiết tại:", duong_dan_csv)
    print("Đã lưu tổng hợp tại:", duong_dan_json)


if __name__ == "__main__":
    main()