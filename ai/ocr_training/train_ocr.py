import argparse
import os
import shutil
import subprocess
import sys

from ai.ocr_training.dataset_ocr import chuan_bi_du_lieu_paddle
from config import cau_hinh


def parse_args():
    parser = argparse.ArgumentParser(description="Fine-tune và xuất đè về đúng đường dẫn A.")
    parser.add_argument("--train-txt", default=cau_hinh.OCR_TRAIN_TXT)
    parser.add_argument("--val-txt", default=cau_hinh.OCR_VAL_TXT)
    parser.add_argument("--img-root", default=cau_hinh.OCR_IMG_ROOT)
    parser.add_argument("--data-dir", default=cau_hinh.OCR_DATA_DIR)
    parser.add_argument("--repo-dir", default=cau_hinh.OCR_REPO_DIR)
    parser.add_argument("--config", default=cau_hinh.OCR_TRAIN_CONFIG)
    parser.add_argument("--pretrained", default=cau_hinh.OCR_PRETRAINED_MODEL)
    parser.add_argument("--epochs", type=int, default=cau_hinh.OCR_EPOCHS)
    parser.add_argument("--batch-size", type=int, default=cau_hinh.OCR_BATCH_SIZE)
    parser.add_argument("--lr", type=float, default=cau_hinh.OCR_LR)
    parser.add_argument("--max-text-length", type=int, default=cau_hinh.OCR_MAX_TEXT_LENGTH)
    parser.add_argument("--use-space-char", action="store_true")
    parser.add_argument("--bo-chu-d", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args()


def _tim_checkpoint(ckpt_dir):
    for ten in ("best_accuracy", "latest"):
        duong_dan = os.path.join(ckpt_dir, ten)
        if os.path.exists(duong_dan + ".pdparams"):
            return duong_dan
    return os.path.join(ckpt_dir, "best_accuracy")


def main():
    args = parse_args()
    duong_dan_a = cau_hinh.DUONG_DAN_WEIGHT_OCR
    ckpt_dir = os.path.join(duong_dan_a, "_ckpt")
    export_dir = os.path.join(duong_dan_a, "_export")
    os.makedirs(ckpt_dir, exist_ok=True)
    os.makedirs(export_dir, exist_ok=True)

    thong_tin = chuan_bi_du_lieu_paddle(
        train_txt=args.train_txt,
        val_txt=args.val_txt,
        img_root=args.img_root,
        out_dir=args.data_dir,
        giu_chu_d=not args.bo_chu_d,
    )

    use_space = "True" if (args.use_space_char or cau_hinh.OCR_USE_SPACE_CHAR) else "False"
    dict_path = os.path.abspath(thong_tin["dict_file"])
    train_label = os.path.abspath(thong_tin["train_label"])
    val_label = os.path.abspath(thong_tin["val_label"])

    train_script = os.path.join(args.repo_dir, "tools", "train.py")
    lenh_train = [
        sys.executable,
        train_script,
        "-c",
        args.config,
        "-o",
        f"Global.pretrained_model={args.pretrained}",
        f"Global.save_model_dir={ckpt_dir}",
        f"Global.epoch_num={args.epochs}",
        f"Global.character_dict_path={dict_path}",
        f"Global.use_space_char={use_space}",
        f"Global.max_text_length={args.max_text_length}",
        f"Train.loader.batch_size_per_card={args.batch_size}",
        f"Train.dataset.label_file_list=[{train_label}]",
        f"Eval.dataset.label_file_list=[{val_label}]",
        f"Optimizer.lr.learning_rate={args.lr}",
    ]

    ckpt_path = _tim_checkpoint(ckpt_dir)
    export_script = os.path.join(args.repo_dir, "tools", "export_model.py")
    lenh_export = [
        sys.executable,
        export_script,
        "-c",
        args.config,
        "-o",
        f"Global.pretrained_model={ckpt_path}",
        f"Global.character_dict_path={dict_path}",
        f"Global.use_space_char={use_space}",
        f"Global.max_text_length={args.max_text_length}",
        f"Global.save_inference_dir={export_dir}",
    ]

    print("Đường dẫn A:", duong_dan_a)
    print("Lệnh train:", " ".join(lenh_train))
    print("Lệnh export:", " ".join(lenh_export))
    if args.dry_run:
        return

    subprocess.run(lenh_train, check=True)

    ckpt_sau_train = _tim_checkpoint(ckpt_dir)
    lenh_export[lenh_export.index(f"Global.pretrained_model={ckpt_path}")] = (
        f"Global.pretrained_model={ckpt_sau_train}"
    )
    subprocess.run(lenh_export, check=True)

    # Đưa file inference về thẳng A, xóa thư mục tạm để không nhầm bản
    for ten_file in os.listdir(export_dir):
        src = os.path.join(export_dir, ten_file)
        if os.path.isfile(src):
            shutil.copy2(src, os.path.join(duong_dan_a, ten_file))

    shutil.rmtree(ckpt_dir, ignore_errors=True)
    shutil.rmtree(export_dir, ignore_errors=True)
    print("Xong, đã quy về đúng:", duong_dan_a)
