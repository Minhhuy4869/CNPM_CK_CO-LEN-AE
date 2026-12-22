import os
import cv2
import numpy as np
import torch
from PIL import Image
from transformers import TrOCRProcessor, VisionEncoderDecoderModel


def chuan_bi_anh_pil(anh_bien_so):
    if anh_bien_so is None or not isinstance(anh_bien_so, np.ndarray) or anh_bien_so.size == 0:
        return None

    if len(anh_bien_so.shape) == 2:
        anh_bgr = cv2.cvtColor(anh_bien_so, cv2.COLOR_GRAY2BGR)
    elif anh_bien_so.shape[2] == 4:
        anh_bgr = cv2.cvtColor(anh_bien_so, cv2.COLOR_BGRA2BGR)
    else:
        anh_bgr = anh_bien_so

    cao, rong = anh_bgr.shape[:2]
    if 0 < rong < 220:
        ty_le = 220.0 / rong
        anh_bgr = cv2.resize(
            anh_bgr,
            (int(round(rong * ty_le)), int(round(cao * ty_le))),
            interpolation=cv2.INTER_CUBIC,
        )

    return Image.fromarray(cv2.cvtColor(anh_bgr, cv2.COLOR_BGR2RGB))


def doc_bien_so_trocr(processor, model, thiet_bi, anh_bien_so, max_tokens=16):
    anh_pil = chuan_bi_anh_pil(anh_bien_so)
    if anh_pil is None or model is None:
        return "", 0.0

    pixel_values = processor(images=anh_pil, return_tensors="pt").pixel_values.to(thiet_bi)
    with torch.no_grad():
        outputs = model.generate(
            pixel_values,
            max_new_tokens=max_tokens,
            return_dict_in_generate=True,
            output_scores=True,
        )

    chuoi_tho = processor.batch_decode(outputs.sequences, skip_special_tokens=True)[0].strip()
    do_tin_cay = 0.0
    if outputs.scores:
        probs = [
            torch.softmax(diem, dim=-1).max(dim=-1).values[0].item()
            for diem in outputs.scores
        ]
        do_tin_cay = sum(probs) / len(probs)
    return chuoi_tho, round(float(max(0.0, min(1.0, do_tin_cay))), 4)


class OcrBienSo:
    def __init__(self, duong_dan_model, duong_dan_bang_ky_tu=None, config_path=None):
        nguon = (
            duong_dan_model
            if (duong_dan_model and os.path.isdir(duong_dan_model))
            else "microsoft/trocr-small-printed"
        )
        self.thiet_bi = "cuda" if torch.cuda.is_available() else "cpu"
        self.processor = TrOCRProcessor.from_pretrained(nguon)
        self.model = VisionEncoderDecoderModel.from_pretrained(nguon).to(self.thiet_bi)
        self.model.eval()

    def doc_ky_tu(self, anh_bien_so):
        return doc_bien_so_trocr(self.processor, self.model, self.thiet_bi, anh_bien_so)