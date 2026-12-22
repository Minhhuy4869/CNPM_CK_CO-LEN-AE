import argparse
import csv
from difflib import SequenceMatcher
import json
import os
import matplotlib.pyplot as plt
import numpy as np

from ai.ocr_bien_so import OcrBienSo
from ai.ocr_training.dataset_ocr import chuan_hoa_nhan, doc_danh_sach_mau
from ai.tien_xu_ly_anh import tien_xu_ly_anh
from config import cau_hinh


def khoang_cach_levenshtein(chuoi_a, chuoi_b):
    m = len(chuoi_a)
    n = len(chuoi_b)
    dp = []
    for i in range(m + 1):
        dp.append([0] * (n + 1))

    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            phi = 0 if chuoi_a[i - 1] == chuoi_b[j - 1] else 1
            dp[i][j] = min(dp[i - 1][j] + 1, dp[i][j - 1] + 1, dp[i - 1][j - 1] + phi)
    return dp[m][n]


def ghep_cap_ky_tu(gt, pred):
    bo_so_sanh = SequenceMatcher(None, gt, pred)
    cap_ky_tu = []

    for tag, i1, i2, j1, j2 in bo_so_sanh.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                cap_ky_tu.append((gt[i1 + k], pred[j1 + k]))
        elif tag == "replace":
            so_cap = max(i2 - i1, j2 - j1)
            for k in range(so_cap):
                c_gt = gt[i1 + k] if (i1 + k) < i2 else "<EPS>"
                c_pr = pred[j1 + k] if (j1 + k) < j2 else "<EPS>"
                cap_ky_tu.append((c_gt, c_pr))
        elif tag == "delete":
            for k in range(i1, i2):
                cap_ky_tu.append((gt[k], "<EPS>"))
        elif tag == "insert":
            for k in range(j1, j2):
                cap_ky_tu.append(("<EPS>", pred[k]))

    return cap_ky_tu


def tinh_chi_so_ky_tu(cap_ky_tu):
    tap_nhan = set()
    for g, p in cap_ky_tu:
        if g != "<EPS>":
            tap_nhan.add(g)
        if p != "<EPS>":
            tap_nhan.add(p)
    nhan_set = sorted(tap_nhan)

    if not nhan_set:
        return {"macro_precision": 0.0, "macro_recall": 0.0, "macro_f1": 0.0}

    tong_p = 0.0
    tong_r = 0.0
    tong_f1 = 0.0

    for ch in nhan_set:
        tp = sum(1 for g, p in cap_ky_tu if g == ch and p == ch)
        fp = sum(1 for g, p in cap_ky_tu if g != ch and p == ch)
        fn = sum(1 for g, p in cap_ky_tu if g == ch and p != ch)

        p = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        r = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * p * r / (p + r)) if (p + r) > 0 else 0.0

        tong_p += p
        tong_r += r
        tong_f1 += f1

    n = len(nhan_set)
    return {
        "macro_precision": round((tong_p / n) * 100.0, 2),
        "macro_recall": round((tong_r / n) * 100.0, 2),
        "macro_f1": round((tong_f1 / n) * 100.0, 2),
    }


def luu_ma_tran_nham_lan(cap_ky_tu, out_dir):
    tap_nhan = set()
    for g, p in cap_ky_tu:
        tap_nhan.add(g)
        tap_nhan.add(p)
    cac_nhan = sorted(tap_nhan)

    vi_tri = {}
    for idx, ch in enumerate(cac_nhan):
        vi_tri[ch] = idx

    m = len(cac_nhan)
    ma_tran = []
    for _ in range(m):
        ma_tran.append([0] * m)

    for g, p in cap_ky_tu:
        ma_tran[vi_tri[g]][vi_tri[p]] += 1

    png_path = os.path.join(out_dir, "confusion_matrix_ocr.png")
    arr = np.array(ma_tran, dtype=float)
    tong_hang = arr.sum(axis=1, keepdims=True)
    arr_chuan = np.divide(arr, tong_hang, out=np.zeros_like(arr), where=tong_hang > 0)

    fig, ax = plt.subplots(figsize=(10, 10))
    im = ax.imshow(arr_chuan, cmap="Blues", vmin=0.0, vmax=1.0)
    ax.set_xticks(range(m))
    ax.set_yticks(range(m))
    ax.set_xticklabels(cac_nhan, rotation=45, ha="right", fontsize=8)
    ax.set_yticklabels(cac_nhan, fontsize=8)
    ax.set_xlabel("PRED")
    ax.set_ylabel("GT")
    ax.set_title("Ma trận nhầm lẫn OCR")
    fig.colorbar(im, ax=ax)
    plt.tight_layout()
    plt.savefig(png_path, dpi=180)
    plt.close(fig)
    return png_path


def parse_args():
    parser = argparse.ArgumentParser(description="Đánh giá PaddleOCR trên tập val.")
    parser.add_argument("--weights", default=cau_hinh.DUONG_DAN_WEIGHT_OCR)
    parser.add_argument("--val-txt", default=cau_hinh.OCR_VAL_TXT)
    parser.add_argument("--img-root", default=cau_hinh.OCR_IMG_ROOT)
    parser.add_argument("--out-dir", default=cau_hinh.OCR_LOG_DIR)
    parser.add_argument("--bo-chu-d", action="store_true")
    return parser.parse_args()


def main():
    args = parse_args()
    os.makedirs(args.out_dir, exist_ok=True)

    giu_chu_d = not args.bo_chu_d
    mau_val = doc_danh_sach_mau(args.val_txt, args.img_root, giu_chu_d=giu_chu_d)
    bo_ocr = OcrBienSo(duong_dan_model=args.weights)

    csv_path = os.path.join(args.out_dir, "val_predictions.csv")
    tong_mau = 0
    dung_tuyet_doi = 0
    tong_ky_tu_gt = 0
    tong_loi_ky_tu = 0
    tong_conf = 0.0
    tat_ca_cap = []

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["image_path", "ground_truth", "prediction", "confidence", "is_exact_match", "edit_distance"])

        for anh_path, gt in mau_val:
            anh = tien_xu_ly_anh(anh_path)
            if anh is None:
                pred = ""
                conf = 0.0
            else:
                pred_tho, conf = bo_ocr.doc_ky_tu(anh)
                pred = chuan_hoa_nhan(pred_tho, doi_d_thanh_d_thuong=not giu_chu_d)

            kc = khoang_cach_levenshtein(gt, pred)
            dung = 1 if gt == pred else 0

            tong_mau += 1
            dung_tuyet_doi += dung
            tong_ky_tu_gt += len(gt)
            tong_loi_ky_tu += kc
            tong_conf += conf
            tat_ca_cap.extend(ghep_cap_ky_tu(gt, pred))

            writer.writerow([anh_path, gt, pred, conf, dung, kc])

    exact_acc = (dung_tuyet_doi / max(1, tong_mau)) * 100.0
    cer = (tong_loi_ky_tu / max(1, tong_ky_tu_gt)) * 100.0
    char_acc = max(0.0, 100.0 - cer)
    chi_so = tinh_chi_so_ky_tu(tat_ca_cap)
    png_path = luu_ma_tran_nham_lan(tat_ca_cap, args.out_dir)

    metrics = {
        "weights": args.weights,
        "total_samples": tong_mau,
        "exact_match_accuracy_pct": round(exact_acc, 2),
        "character_accuracy_pct": round(char_acc, 2),
        "character_error_rate_pct": round(cer, 2),
        "macro_precision_pct": chi_so["macro_precision"],
        "macro_recall_pct": chi_so["macro_recall"],
        "macro_f1_pct": chi_so["macro_f1"],
        "avg_confidence": round(tong_conf / max(1, tong_mau), 4),
        "confusion_matrix_png": png_path,
    }

    json_path = os.path.join(args.out_dir, "metrics.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)

    print(json.dumps(metrics, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
