import argparse
import glob
import importlib.util
import os
import shutil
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
    parser.add_argument("--weights", default=cau_hinh.OCR_WEIGHTS_GOC or None, help="Checkpoint .keras để fine-tune.")
    parser.add_argument("--plate-config-file", default=cau_hinh.OCR_PLATE_CONFIG_GOC or None, help="File YAML khớp checkpoint.")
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


def _chon_module_train():
    for mod in ("fast_plate_ocr.cli.train", "fast_plate_ocr.train"):
        if importlib.util.find_spec(mod) is not None:
            return mod
    return "fast_plate_ocr.train"


def _dong_bo_ve_duong_dan_a(save_dir, generated_config_path, explicit_config_path):
    target_weights = os.path.abspath(cau_hinh.DUONG_DAN_WEIGHT_OCR)
    cac_file_keras = [
        p for p in glob.glob(os.path.join(save_dir, "*.keras"))
        if os.path.abspath(p) != target_weights
    ]
    if cac_file_keras:
        file_moi_nhat = max(cac_file_keras, key=os.path.getmtime)
        os.makedirs(os.path.dirname(target_weights) or ".", exist_ok=True)
        shutil.copy2(file_moi_nhat, target_weights)
        print(f"Đã ghi đè trọng số mới ({os.path.basename(file_moi_nhat)}) -> {cau_hinh.DUONG_DAN_WEIGHT_OCR}")

    target_config = os.path.abspath(cau_hinh.DUONG_DAN_CONFIG_OCR)
    source_config = (
        explicit_config_path
        if (explicit_config_path and os.path.isfile(explicit_config_path))
        else generated_config_path
    )
    if source_config and os.path.isfile(source_config):
        if os.path.abspath(source_config) != target_config:
            os.makedirs(os.path.dirname(target_config) or ".", exist_ok=True)
            shutil.copy2(source_config, target_config)
            print(f"Đã đồng bộ plate_config.yaml -> {cau_hinh.DUONG_DAN_CONFIG_OCR}")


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

    config_path = args.plate_config_file
    if not config_path or not os.path.isfile(config_path):
        config_path = info["plate_config"]

    weights_path = args.weights
    if weights_path and not os.path.isfile(weights_path):
        print(f"CẢNH BÁO: Không thấy {weights_path}, sẽ train từ mặc định của fast-plate-ocr.")
        weights_path = None

    print(
        f"Train: {info['train_count']} mẫu | Val: {info['val_count']} mẫu | "
        f"max_label_len={info['max_label_len']} | slots={info['max_plate_slots']}"
    )

    train_module = _chon_module_train()
    cmd = [
        sys.executable,
        "-m",
        train_module,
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
    if weights_path:
        cmd.extend(["--weights", weights_path])

    print("Lệnh CLI:", " ".join(cmd))
    if args.dry_run:
        return

    subprocess.run(cmd, check=True)
    _dong_bo_ve_duong_dan_a(args.save_dir, info["plate_config"], args.plate_config_file)


if __name__ == "__main__":
    main()