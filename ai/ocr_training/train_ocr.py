import argparse
import os
import cv2
import numpy as np
import torch
from PIL import Image
from torch.utils.data import Dataset, DataLoader
from transformers import TrOCRProcessor, VisionEncoderDecoderModel

from ai.ocr_training.dataset_ocr import doc_danh_sach_mau
from config import cau_hinh


def chuan_bi_anh_pil_train(anh_path):
    anh_bgr = cv2.imread(anh_path, cv2.IMREAD_COLOR)
    if anh_bgr is None or anh_bgr.size == 0:
        return Image.open(anh_path).convert("RGB")

    cao, rong = anh_bgr.shape[:2]
    if 0 < rong < 220:
        ty_le = 220.0 / rong
        anh_bgr = cv2.resize(
            anh_bgr,
            (int(round(rong * ty_le)), int(round(cao * ty_le))),
            interpolation=cv2.INTER_CUBIC,
        )
    return Image.fromarray(cv2.cvtColor(anh_bgr, cv2.COLOR_BGR2RGB))


class BienSoDataset(Dataset):
    def __init__(self, cac_mau, processor, max_len=16):
        self.cac_mau = cac_mau
        self.processor = processor
        self.max_len = max_len

    def __len__(self):
        return len(self.cac_mau)

    def __getitem__(self, idx):
        anh_path, nhan = self.cac_mau[idx]
        anh = chuan_bi_anh_pil_train(anh_path)
        pixel_values = self.processor(images=anh, return_tensors="pt").pixel_values.squeeze(0)

        labels = self.processor.tokenizer(
            nhan,
            padding="max_length",
            max_length=self.max_len,
            truncation=True,
        ).input_ids
        pad_id = self.processor.tokenizer.pad_token_id
        labels = [x if x != pad_id else -100 for x in labels]
        return pixel_values, torch.tensor(labels, dtype=torch.long)


def _cau_hinh_token_dac_biet(model, tokenizer, max_len):
    decoder_start_id = (
        tokenizer.bos_token_id
        if tokenizer.bos_token_id is not None
        else tokenizer.cls_token_id
    )
    eos_id = (
        tokenizer.eos_token_id
        if tokenizer.eos_token_id is not None
        else tokenizer.sep_token_id
    )
    pad_id = tokenizer.pad_token_id

    if decoder_start_id is not None:
        model.config.decoder_start_token_id = decoder_start_id
    if pad_id is not None:
        model.config.pad_token_id = pad_id
    if eos_id is not None:
        model.config.eos_token_id = eos_id
    model.config.vocab_size = model.config.decoder.vocab_size
    model.config.max_length = max_len
    model.config.num_beams = 1


def huan_luyen_trocr(train_txt, img_root, out_dir, model_id, epochs, batch_size, lr, max_len, giu_chu_d=True):
    cac_mau = doc_danh_sach_mau(train_txt, img_root, giu_chu_d=giu_chu_d)
    if not cac_mau:
        raise ValueError(f"Không đọc được mẫu train nào từ: {train_txt}")

    thiet_bi = "cuda" if torch.cuda.is_available() else "cpu"
    processor = TrOCRProcessor.from_pretrained(model_id)
    model = VisionEncoderDecoderModel.from_pretrained(model_id).to(thiet_bi)
    _cau_hinh_token_dac_biet(model, processor.tokenizer, max_len)

    loader = DataLoader(
        BienSoDataset(cac_mau, processor, max_len=max_len),
        batch_size=batch_size,
        shuffle=True,
    )
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr)
    os.makedirs(out_dir, exist_ok=True)

    for epoch in range(1, epochs + 1):
        model.train()
        tong_loss = 0.0
        for pixel_values, labels in loader:
            optimizer.zero_grad()
            loss = model(
                pixel_values=pixel_values.to(thiet_bi),
                labels=labels.to(thiet_bi),
            ).loss
            loss.backward()
            optimizer.step()
            tong_loss += loss.item()

        loss_tb = tong_loss / max(1, len(loader))
        print(f"Epoch {epoch}/{epochs} - Loss TB: {loss_tb:.4f}")

        ckpt_epoch_dir = os.path.join(out_dir, f"checkpoint-epoch-{epoch}")
        os.makedirs(ckpt_epoch_dir, exist_ok=True)
        model.save_pretrained(ckpt_epoch_dir)
        processor.save_pretrained(ckpt_epoch_dir)

    model.save_pretrained(out_dir)
    processor.save_pretrained(out_dir)
    print("Đã lưu xong TrOCR tại:", out_dir)


def main():
    parser = argparse.ArgumentParser(description="Fine-tune TrOCR cho biển số Việt Nam.")
    parser.add_argument("--train-txt", default=cau_hinh.OCR_TRAIN_TXT)
    parser.add_argument("--img-root", default=cau_hinh.OCR_IMG_ROOT)
    parser.add_argument("--out-dir", default=cau_hinh.DUONG_DAN_WEIGHT_OCR)
    parser.add_argument("--model-id", default=cau_hinh.TROCR_MODEL_ID)
    parser.add_argument("--epochs", type=int, default=cau_hinh.OCR_EPOCHS)
    parser.add_argument("--batch-size", type=int, default=cau_hinh.OCR_BATCH_SIZE)
    parser.add_argument("--lr", type=float, default=cau_hinh.OCR_LR)
    parser.add_argument("--max-len", type=int, default=cau_hinh.OCR_MAX_TEXT_LENGTH)
    parser.add_argument("--bo-chu-d", action="store_true")
    args = parser.parse_args()

    huan_luyen_trocr(
        train_txt=args.train_txt,
        img_root=args.img_root,
        out_dir=args.out_dir,
        model_id=args.model_id,
        epochs=args.epochs,
        batch_size=args.batch_size,
        lr=args.lr,
        max_len=args.max_len,
        giu_chu_d=not args.bo_chu_d,
    )


if __name__ == "__main__":
    main()