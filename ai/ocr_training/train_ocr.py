import argparse
import os
import subprocess
import sys

from ai.ocr_training.dataset_ocr import chuan_bi_du_lieu_fast_plate
from config import cau_hinh


def parse_args():
    parser = argparse.ArgumentParser(description="Huấn luyện fast-plate-ocr trên dữ liệu biển số Việt Nam.")
    parser.add_argument("--train-txt", default=cau_hinh.OCR_TRAIN_TXT)
    parser.add_argument("--val-txt", default=cau_hinh.OCR_VAL_TXT)
    parser.add_argument("--img-root", default=cau_hinh.OCR_IMG_ROOT)
    parser.add_argument("--charset-file", default=None)
    parser.add_argument("--data-dir", default=cau_hinh.OCR_DATA_DIR)
    parser.add_argument("--save-dir", default=cau_hinh.OCR_SAVE_DIR)
    parser.add_argument("--log-dir", default=cau_hinh.OCR_LOG_DIR)
    parser.add_argument("--model", default=cau_hinh.OCR_MODEL)
    parser.add_argument("--weights", default=cau_hinh.OCR_WEIGHTS_GOC or None, help="Checkpoint .keras để fine-tune (phải khớp alphabet/slots).")
    parser.add_argument("--plate-config-file", default=cau_hinh.OCR_PLATE_CONFIG_GOC or None, help="Dùng file YAML có sẵn thay vì tự sinh.")
    parser.add_argument("--max-slots", type=int, default=0)
    parser.add_argument("--epochs", type=int, default=cau_hinh.OCR_EPOCHS)
    parser.add_argument("--batch-size", type=int, default=cau_hinh.OCR_BATCH_SIZE)
    parser.add_argument("--lr", type=float, default=cau_hinh.OCR_LR)
    parser.add_argument("--img-height", type=int, default=cau_hinh.OCR_IMG_HEIGHT)
    parser.add_argument("--img-width", type=int, default=cau_hinh.OCR_IMG_WIDTH)
    parser.add_argument("--seed", type=int, default=cau_hinh.OCR_SEED)
    parser.add_argument("--bo-chu-d", action="store_true")
    parser.add_argument("--dry-run", action="store_true", help="Chỉ kiểm tra dữ liệu và in lệnh CLI.")
    return parser.parse_args()


def main():
    args = parse_args()
    os.makedirs(args.save_dir, exist_ok=True)
    os.makedirs(args.log_dir, exist_ok=True)

    info = chuan_bi_du_lieu_fast_plate(
        train_txt=args.train_txt,
        val_txt=args.val_txt,
        img_root=args.img_root,
        out_dir=args.data_dir,
        charset_file=args.charset_file,
        giu_chu_d=not args.bo_chu_d,
        img_height=args.img_height,
        img_width=args.img_width,
        max_slots_override=args.max_slots or None,
    )
    config_path = args.plate_config_file or info["plate_config"]

    if args.weights and not args.plate_config_file:
        print(
            "CẢNH BÁO: Bạn đang fine-tune với --weights nhưng dùng config tự sinh. "
            "Hãy đảm bảo alphabet & max_plate_slots khớp checkpoint gốc."
        )

    print(
        f"Train: {info['train_count']} mẫu | Val: {info['val_count']} mẫu | "
        f"max_label_len={info['max_label_len']} | slots={info['max_plate_slots']}"
    )

    cmd = [
        sys.executable,
        "-m",
        "fast_plate_ocr.train",
        "train",
        "--annotations",
        info["train_csv"],
        "--val-annotations",
        info["val_csv"],
        "--plate-config-file",
        config_path,
        "--model",
        args.model,
        "--epochs",
        str(args.epochs),
        "--batch-size",
        str(args.batch_size),
        "--lr",
        str(args.lr),
        "--seed",
        str(args.seed),
        "--output-dir",
        args.save_dir,
    ]
    if args.weights:
        cmd.extend(["--weights", args.weights])

    print("Lệnh CLI:", " ".join(cmd))
    if args.dry_run:
        return
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    main()
