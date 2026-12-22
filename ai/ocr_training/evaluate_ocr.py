import argparse
import csv
from difflib import SequenceMatcher
import json
import os

from ai.ocr_bien_so import OcrBienSo
from ai.ocr_training.dataset_ocr import chuan_hoa_nhan, doc_danh_sach_mau
from ai.tien_xu_ly_anh import tien_xu_ly_anh
from config import cau_hinh


def khoang_cach_levenshtein(chuoi_a, chuoi_b):
    m, n = len(chuoi_a), len(chuoi_b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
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
    """Ghép cặp ký tự GT và PRED để tính Precision/Recall/F1 và ma trận nhầm lẫn."""
    matcher = SequenceMatcher(None, gt, pred)
    cap_ky_tu = []

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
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
    """Tính Precision, Recall, F1 (macro & weighted) trên từng ký tự (bỏ <EPS>)."""
    nhan_set = sorted({c_gt for c_gt, _ in cap_ky_tu if c_gt != "<EPS>"} | {c_pr for _, c_pr in cap_ky_tu if c_pr != "<EPS>"})
    if not nhan_set:
        return {
            "macro_precision": 0.0,
            "macro_recall": 0.0,
            "macro_f1": 0.0,
            "weighted_f1": 0.0,
            "per_char": {},
        }

    tong_support = 0
    tong_f1_co_trong_so = 0.0
    tong_p = 0.0
    tong_r = 0.0
    tong_f1 = 0.0
    chi_tiet = {}

    for ch in nhan_set:
        tp = sum(1 for g, p in cap_ky_tu if g == ch and p == ch)
        fp = sum(1 for g, p in cap_ky_tu if g != ch and p == ch)
        fn = sum(1 for g, p in cap_ky_tu if g == ch and p != ch)
        support = tp + fn

        p = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        r = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * p * r / (p + r)) if (p + r) > 0 else 0.0

        chi_tiet[ch] = {
            "precision": round(p, 4),
            "recall": round(r, 4),
            "f1": round(f1, 4),
            "support": support,
        }

        tong_p += p
        tong_r += r
        tong_f1 += f1
        tong_support += support
        tong_f1_co_trong_so += f1 * support

    n = len(nhan_set)
    return {
        "macro_precision": round((tong_p / n) * 100.0, 2),
        "macro_recall": round((tong_r / n) * 100.0, 2),
        "macro_f1": round((tong_f1 / n) * 100.0, 2),
        "weighted_f1": round((tong_f1_co_trong_so / max(1, tong_support)) * 100.0, 2),
        "per_char": chi_tiet,
    }


def luu_ma_tran_nham_lan(cap_ky_tu, out_dir):
    """Lưu ma trận nhầm lẫn CSV + vẽ ảnh PNG bằng matplotlib."""
    nhan_gt = sorted({g for g, _ in cap_ky_tu})
    nhan_pr = sorted({p for _, p in cap_ky_tu})
    cac_nhan = sorted(set(nhan_gt) | set(nhan_pr))

    idx_map = {ch: i for i, ch in enumerate(cac_nhan)}
    m = len(cac_nhan)
    ma_tran = [[0] * m for _ in range(m)]

    cap_sai = {}
    for g, p in cap_ky_tu:
        ma_tran[idx_map[g]][idx_map[p]] += 1
        if g != p:
            cap_sai[(g, p)] = cap_sai.get((g, p), 0) + 1

    csv_matrix_path = os.path.join(out_dir, "confusion_matrix_counts.csv")
    with open(csv_matrix_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["GT\\PRED"] + cac_nhan)
        for i, ch in enumerate(cac_nhan):
            writer.writerow([ch] + ma_tran[i])

    top_sai = [
        {"gt": g, "pred": p, "count": sl}
        for (g, p), sl in sorted(cap_sai.items(), key=lambda x: x[1], reverse=True)[:20]
    ]
    top_sai_path = os.path.join(out_dir, "top_confusions.json")
    with open(top_sai_path, "w", encoding="utf-8") as f:
        json.dump(top_sai, f, indent=2, ensure_ascii=False)

    png_path = os.path.join(out_dir, "confusion_matrix_ocr.png")
    try:
        import matplotlib.pyplot as plt
        import numpy as np

        arr = np.array(ma_tran, dtype=float)
        hang_tong = arr.sum(axis=1, keepdims=True)
        arr_chuan = np.divide(arr, hang_tong, out=np.zeros_like(arr), where=hang_tong > 0)

        fig_size = max(8, min(18, m * 0.45))
        fig, ax = plt.subplots(figsize=(fig_size, fig_size))
        im = ax.imshow(arr_chuan, cmap="Blues", vmin=0.0, vmax=1.0)

        ax.set_xticks(range(m))
        ax.set_yticks(range(m))
        ax.set_xticklabels(cac_nhan, rotation=45, ha="right", fontsize=8)
        ax.set_yticklabels(cac_nhan, fontsize=8)
        ax.set_xlabel("Ký tự dự đoán (PRED)")
        ax.set_ylabel("Ký tự thực tế (GT)")
        ax.set_title("Ma trận nhầm lẫn ký tự OCR (chuẩn hóa theo hàng)")

        if m <= 38:
            for i in range(m):
                for j in range(m):
                    if ma_tran[i][j] > 0:
                        mau = "white" if arr_chuan[i, j] > 0.5 else "black"
                        ax.text(j, i, str(ma_tran[i][j]), ha="center", va="center", color=mau, fontsize=7)

        fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        plt.tight_layout()
        plt.savefig(png_path, dpi=200)
        plt.close(fig)
    except Exception as exc:
        print(f"Không vẽ được PNG ma trận nhầm lẫn: {exc}")
        png_path = None

    return csv_matrix_path, top_sai_path, png_path


def parse_args():
    parser = argparse.ArgumentParser(description="Đánh giá đầy đủ fast-plate-ocr trên tập val.")
    parser.add_argument("--weights", default=cau_hinh.DUONG_DAN_WEIGHT_OCR)
    parser.add_argument("--plate-config", default=cau_hinh.DUONG_DAN_CONFIG_OCR)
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
    bo_ocr = OcrBienSo(duong_dan_model=args.weights, config_path=args.plate_config)

    csv_path = os.path.join(args.out_dir, "val_predictions.csv")
    tong_mau = 0
    so_loi_doc_anh = 0
    so_du_doan_rong = 0
    dung_tuyet_doi = 0
    lech_do_dai = 0
    tong_ky_tu_gt = 0
    tong_loi_ky_tu = 0
    tong_conf = 0.0
    conf_dung = []
    conf_sai = []
    tat_ca_cap = []

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            ["image_path", "ground_truth", "prediction", "confidence", "is_exact_match", "edit_distance", "status"]
        )

        for anh_path, gt in mau_val:
            anh = tien_xu_ly_anh(anh_path)
            if anh is None:
                so_loi_doc_anh += 1
                kc = len(gt)
                tong_mau += 1
                tong_ky_tu_gt += len(gt)
                tong_loi_ky_tu += kc
                lech_do_dai += len(gt)
                conf_sai.append(0.0)
                tat_ca_cap.extend(ghep_cap_ky_tu(gt, ""))
                writer.writerow([anh_path, gt, "", 0.0, 0, kc, "IMAGE_READ_ERROR"])
                continue

            pred_tho, conf = bo_ocr.doc_ky_tu(anh)
            pred = chuan_hoa_nhan(pred_tho, doi_d_thanh_d_thuong=not giu_chu_d)
            if not pred:
                so_du_doan_rong += 1
                status = "EMPTY_PREDICTION"
            else:
                status = "OK"

            kc = khoang_cach_levenshtein(gt, pred)
            dung = int(gt == pred)

            tong_mau += 1
            tong_ky_tu_gt += len(gt)
            tong_loi_ky_tu += kc
            lech_do_dai += abs(len(gt) - len(pred))
            tong_conf += conf
            dung_tuyet_doi += dung

            if dung:
                conf_dung.append(conf)
            else:
                conf_sai.append(conf)

            tat_ca_cap.extend(ghep_cap_ky_tu(gt, pred))
            writer.writerow([anh_path, gt, pred, conf, dung, kc, status])

    exact_acc = (dung_tuyet_doi / max(1, tong_mau)) * 100.0
    cer = (tong_loi_ky_tu / max(1, tong_ky_tu_gt)) * 100.0
    char_acc = max(0.0, 100.0 - cer)
    avg_conf = tong_conf / max(1, tong_mau)
    avg_conf_dung = sum(conf_dung) / max(1, len(conf_dung)) if conf_dung else 0.0
    avg_conf_sai = sum(conf_sai) / max(1, len(conf_sai)) if conf_sai else 0.0

    chi_so_ky_tu = tinh_chi_so_ky_tu(tat_ca_cap)
    matrix_csv, top_sai_json, matrix_png = luu_ma_tran_nham_lan(tat_ca_cap, args.out_dir)

    metrics = {
        "weights": args.weights,
        "plate_config": args.plate_config,
        "total_samples": tong_mau,
        "failed_image_read_count": so_loi_doc_anh,
        "empty_prediction_count": so_du_doan_rong,
        "exact_match_count": dung_tuyet_doi,
        "exact_match_accuracy_pct": round(exact_acc, 2),
        "character_accuracy_pct": round(char_acc, 2),
        "character_error_rate_pct": round(cer, 2),
        "macro_precision_pct": chi_so_ky_tu["macro_precision"],
        "macro_recall_pct": chi_so_ky_tu["macro_recall"],
        "macro_f1_pct": chi_so_ky_tu["macro_f1"],
        "weighted_f1_pct": chi_so_ky_tu["weighted_f1"],
        "avg_length_diff": round(lech_do_dai / max(1, tong_mau), 3),
        "avg_confidence": round(avg_conf, 4),
        "avg_confidence_correct": round(avg_conf_dung, 4),
        "avg_confidence_wrong": round(avg_conf_sai, 4),
        "predictions_csv": csv_path,
        "confusion_matrix_csv": matrix_csv,
        "confusion_matrix_png": matrix_png,
        "top_confusions_json": top_sai_json,
        "per_char_metrics": chi_so_ky_tu["per_char"],
    }

    json_path = os.path.join(args.out_dir, "metrics.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)

    print(json.dumps({k: v for k, v in metrics.items() if k != "per_char_metrics"}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
