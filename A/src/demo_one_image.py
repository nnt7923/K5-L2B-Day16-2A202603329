"""TV2 · Demo: chạy lại detector trên MỘT ảnh DEV và vẽ khung.

Chỉ dùng ảnh dev (nhãn dev đã mở cho cả nhóm), nên không đụng nhãn pool trước khi khóa.
Chạy:
  python A/src/demo_one_image.py            -> ảnh dev đầu tiên
  python A/src/demo_one_image.py <img_id>   -> ảnh dev cụ thể
Đầu ra: A/outputs/private/demo_<img_id>.jpg (thư mục này không push)

Màu: xanh dương = dự đoán (conf >= CONF_T) | xám = dự đoán tin cậy thấp (CONF_SAVE <= conf < CONF_T)
     xanh lá = người nhỏ (nhãn) đã được phát hiện | đỏ = người nhỏ bị bỏ sót
"""
import json, sys
from PIL import Image, ImageDraw
from config import COCO_IMG, OUT, MODEL, IMGSZ, CONF_SAVE, CONF_T
from metrics import small_gt_boxes, small_misses


def main():
    from ultralytics import YOLO
    sp = json.load(open(OUT / "splits.json", encoding="utf-8-sig"))
    gt = json.load(open(OUT / "dev_gt.json", encoding="utf-8-sig"))
    i = int(sys.argv[1]) if len(sys.argv) > 1 else sp["dev"][0]
    if i not in sp["dev"]:
        sys.exit(f"{i} không thuộc dev. Demo chỉ dùng ảnh dev để không mở nhãn pool trước khi khóa.")
    path = COCO_IMG / sp["files"][str(i)]
    r = YOLO(MODEL).predict(str(path), conf=CONF_SAVE, classes=[0], imgsz=IMGSZ, verbose=False)[0]
    preds = [{"box": [float(v) for v in b], "conf": float(c)}
             for b, c in zip(r.boxes.xyxy.cpu().tolist(), r.boxes.conf.cpu().tolist())]
    anns = gt[str(i)]
    missed = {tuple(m) for m in small_misses(anns, preds)}
    im = Image.open(path).convert("RGB")
    d = ImageDraw.Draw(im)
    for p in preds:
        d.rectangle(p["box"], outline=(40, 120, 255) if p["conf"] >= CONF_T else (150, 150, 150), width=2)
    for g in small_gt_boxes(anns):
        d.rectangle(g, outline=(255, 0, 0) if tuple(g) in missed else (0, 200, 0), width=3)
    dst = OUT / "private"
    dst.mkdir(exist_ok=True)
    dst = dst / f"demo_{i}.jpg"
    im.save(dst)
    n_small = len(small_gt_boxes(anns))
    print(f"ảnh {i}: {len(preds)} dự đoán ({sum(p['conf'] >= CONF_T for p in preds)} >= {CONF_T}), "
          f"{n_small} người nhỏ (nhãn), {len(missed)} bị bỏ sót -> {dst}")


if __name__ == "__main__":
    main()
