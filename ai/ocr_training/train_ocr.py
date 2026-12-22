import argparse
import csv
import os
import time
import torch
import torch.nn as nn
from torch.utils.data import DataLoader

from ai.ocr_training.dataset_ocr import (
    DatasetBienSoOCR,
    doc_bang_ky_tu,
    gop_batch_ocr,
)


class MoHinhCRNN(nn.Module):
    """Mô hình CRNN (CNN + BiLSTM + Linear) dùng với CTC Loss."""

    def __init__(self, so_lop, so_kenh_vao=1, hidden_size=256):
        super().__init__()

        self.cnn = nn.Sequential(
            nn.Conv2d(so_kenh_vao, 64, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=2, stride=2),  # H/2, W/2

            nn.Conv2d(64, 128, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=2, stride=2),  # H/4, W/4

            nn.Conv2d(128, 256, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(inplace=True),
            nn.Conv2d(256, 256, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=(2, 1), stride=(2, 1)),  # H/8, W/4

            nn.Conv2d(256, 512, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(512),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=(2, 1), stride=(2, 1)),  # H/16, W/4

            nn.Conv2d(512, 512, kernel_size=2, stride=1, padding=0),
            nn.BatchNorm2d(512),
            nn.ReLU(inplace=True),
        )

        self.rnn = nn.LSTM(
            input_size=512,
            hidden_size=hidden_size,
            num_layers=2,
            bidirectional=True,
            batch_first=False,
            dropout=0.2,
        )
        self.bo_phan_loai = nn.Linear(hidden_size * 2, so_lop)

    def forward(self, x):
        # x: [B, 1, 32, W]
        dac_trung = self.cnn(x)  # [B, 512, 1, W']
        dac_trung = dac_trung.squeeze(2)  # [B, 512, W']
        dac_trung = dac_trung.permute(2, 0, 1)  # [W', B, 512] -> chuỗi theo thời gian

        chuoi_rnn, _ = self.rnn(dac_trung)  # [W', B, 2*hidden]
        logits = self.bo_phan_loai(chuoi_rnn)  # [W', B, so_lop]
        return logits


def giai_ma_ctc_tham_lam(logits, idx_to_char):
    """Giải mã CTC đơn giản (greedy decoding): gộp ký tự lặp và bỏ blank (0)."""
    chi_so_du_doan = torch.argmax(logits, dim=2)  # [T, B]
    chi_so_du_doan = chi_so_du_doan.permute(1, 0).detach().cpu().tolist()  # [B, T]

    danh_sach_chuoi = []
    for chuoi_idx in chi_so_du_doan:
        ky_tu_da_chon = []
        idx_truoc = 0
        for idx in chuoi_idx:
            if idx != 0 and idx != idx_truoc:
                if idx in idx_to_char:
                    ky_tu_da_chon.append(idx_to_char[idx])
            idx_truoc = idx
        danh_sach_chuoi.append("".join(ky_tu_da_chon))

    return danh_sach_chuoi


def tao_idx_to_char(bang_ky_tu):
    bang_anh_xa = {}
    vi_tri = 1
    for ky_tu in bang_ky_tu:
        bang_anh_xa[vi_tri] = ky_tu
        vi_tri = vi_tri + 1
    return bang_anh_xa


def danh_gia_nhanh(mo_hinh, loader_val, ham_loss, thiet_bi, idx_to_char):
    mo_hinh.eval()
    tong_loss = 0.0
    so_batch = 0
    so_dung_tuyet_doi = 0
    tong_mau = 0

    with torch.no_grad():
        for batch_anh, batch_nhan, do_dai_nhan, chuoi_goc, _ in loader_val:
            batch_anh = batch_anh.to(thiet_bi)
            batch_nhan = batch_nhan.to(thiet_bi)
            do_dai_nhan = do_dai_nhan.to(thiet_bi)

            logits = mo_hinh(batch_anh)  # [T, B, C]
            log_probs = torch.log_softmax(logits, dim=2)

            so_buoc_thoi_gian = logits.size(0)
            kich_thuoc_batch = logits.size(1)
            do_dai_dau_ra = torch.full(
                size=(kich_thuoc_batch,),
                fill_value=so_buoc_thoi_gian,
                dtype=torch.long,
                device=thiet_bi,
            )

            loss = ham_loss(log_probs, batch_nhan, do_dai_dau_ra, do_dai_nhan)
            tong_loss = tong_loss + float(loss.item())
            so_batch = so_batch + 1

            chuoi_du_doan = giai_ma_ctc_tham_lam(logits, idx_to_char)
            for idx in range(len(chuoi_goc)):
                tong_mau = tong_mau + 1
                if chuoi_du_doan[idx] == chuoi_goc[idx]:
                    so_dung_tuyet_doi = so_dung_tuyet_doi + 1

    val_loss = tong_loss / max(1, so_batch)
    val_acc = (so_dung_tuyet_doi / max(1, tong_mau)) * 100.0
    return val_loss, val_acc


def parse_args():
    parser = argparse.ArgumentParser(description="Huấn luyện CRNN + CTC cho OCR biển số.")
    parser.add_argument("--train-txt", default="ocr_data/labels/train.txt")
    parser.add_argument("--val-txt", default="ocr_data/labels/val.txt")
    parser.add_argument("--img-root", default="ocr_data")
    parser.add_argument("--charset-file", default="ocr_data/labels/charset.txt")
    parser.add_argument("--save-dir", default="models/ocr")
    parser.add_argument("--log-dir", default="outputs/ocr_eval")
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--img-height", type=int, default=32)
    parser.add_argument("--img-width", type=int, default=128)
    parser.add_argument("--num-workers", type=int, default=0)
    return parser.parse_args()


def main():
    args = parse_args()
    os.makedirs(args.save_dir, exist_ok=True)
    os.makedirs(args.log_dir, exist_ok=True)

    thiet_bi = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print("Đang dùng thiết bị:", thiet_bi)

    bang_ky_tu = doc_bang_ky_tu(args.charset_file, co_chu_d=False)
    # Lưu bảng ký tự để lúc suy luận/đánh giá luôn đồng bộ
    file_charset = open(args.charset_file, "w", encoding="utf-8")
    for ky_tu in bang_ky_tu:
        file_charset.write(ky_tu + "\n")
    file_charset.close()

    idx_to_char = tao_idx_to_char(bang_ky_tu)
    so_lop = len(bang_ky_tu) + 1  # +1 cho CTC blank (index 0)

    tap_train = DatasetBienSoOCR(
        duong_dan_txt=args.train_txt,
        thu_muc_goc_anh=args.img_root,
        bang_ky_tu=bang_ky_tu,
        chieu_cao=args.img_height,
        chieu_rong=args.img_width,
        la_tap_huan_luyen=True,
    )
    tap_val = DatasetBienSoOCR(
        duong_dan_txt=args.val_txt,
        thu_muc_goc_anh=args.img_root,
        bang_ky_tu=bang_ky_tu,
        chieu_cao=args.img_height,
        chieu_rong=args.img_width,
        la_tap_huan_luyen=False,
    )

    print("Số mẫu train:", len(tap_train), "| Số mẫu val:", len(tap_val))

    loader_train = DataLoader(
        tap_train,
        batch_size=args.batch_size,
        shuffle=True,
        num_workers=args.num_workers,
        collate_fn=gop_batch_ocr,
    )
    loader_val = DataLoader(
        tap_val,
        batch_size=args.batch_size,
        shuffle=False,
        num_workers=args.num_workers,
        collate_fn=gop_batch_ocr,
    )

    mo_hinh = MoHinhCRNN(so_lop=so_lop, so_kenh_vao=1, hidden_size=256).to(thiet_bi)
    ham_loss = nn.CTCLoss(blank=0, zero_infinity=True)
    toi_uu = torch.optim.Adam(mo_hinh.parameters(), lr=args.lr)

    lich_su_file = open(os.path.join(args.log_dir, "train_history.csv"), "w", newline="", encoding="utf-8")
    ghi_csv = csv.writer(lich_su_file)
    ghi_csv.writerow(["epoch", "train_loss", "val_loss", "val_exact_acc", "seconds"])

    val_acc_tot_nhat = -1.0

    for epoch in range(1, args.epochs + 1):
        bat_dau = time.time()
        mo_hinh.train()

        tong_train_loss = 0.0
        so_batch = 0

        for batch_anh, batch_nhan, do_dai_nhan, _, _ in loader_train:
            batch_anh = batch_anh.to(thiet_bi)
            batch_nhan = batch_nhan.to(thiet_bi)
            do_dai_nhan = do_dai_nhan.to(thiet_bi)

            toi_uu.zero_grad()
            logits = mo_hinh(batch_anh)
            log_probs = torch.log_softmax(logits, dim=2)

            so_buoc_thoi_gian = logits.size(0)
            kich_thuoc_batch = logits.size(1)
            do_dai_dau_ra = torch.full(
                size=(kich_thuoc_batch,),
                fill_value=so_buoc_thoi_gian,
                dtype=torch.long,
                device=thiet_bi,
            )

            loss = ham_loss(log_probs, batch_nhan, do_dai_dau_ra, do_dai_nhan)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(mo_hinh.parameters(), max_norm=5.0)
            toi_uu.step()

            tong_train_loss = tong_train_loss + float(loss.item())
            so_batch = so_batch + 1

        train_loss = tong_train_loss / max(1, so_batch)
        val_loss, val_acc = danh_gia_nhanh(mo_hinh, loader_val, ham_loss, thiet_bi, idx_to_char)
        thoi_gian = round(time.time() - bat_dau, 2)

        print(
            f"Epoch {epoch}/{args.epochs} | "
            f"train_loss={train_loss:.4f} | val_loss={val_loss:.4f} | "
            f"val_acc={val_acc:.2f}% | {thoi_gian}s"
        )
        ghi_csv.writerow([epoch, round(train_loss, 4), round(val_loss, 4), round(val_acc, 2), thoi_gian])
        lich_su_file.flush()

        checkpoint = {
            "epoch": epoch,
            "model_state_dict": mo_hinh.state_dict(),
            "charset": bang_ky_tu,
            "img_height": args.img_height,
            "img_width": args.img_width,
            "val_acc": val_acc,
        }
        torch.save(checkpoint, os.path.join(args.save_dir, "last_crnn.pt"))

        if val_acc >= val_acc_tot_nhat:
            val_acc_tot_nhat = val_acc
            torch.save(checkpoint, os.path.join(args.save_dir, "best_crnn.pt"))

    lich_su_file.close()
    print("Hoàn tất huấn luyện. Val exact acc cao nhất:", round(val_acc_tot_nhat, 2), "%")


if __name__ == "__main__":
    main()