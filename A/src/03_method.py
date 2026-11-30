"""TV3 · Bước 4 và 5.2: phát triển cách tìm trên DEV, rồi chọn top-K từ POOL.

Chạy:
  python A/src/03_method.py eval     -> so các cách tính điểm trên dev (outputs/dev_eval.json)
  python A/src/03_method.py select   -> outputs/proposed.json (top-K trên pool)
Quy tắc: file này chỉ được đọc nhãn DEV (outputs/dev_gt.json), không bao giờ đọc nhãn pool.
"""
import json, random, sys
from config import OUT, K, SMALL_H, CONF_T
from metrics import has_small_miss, iou


def _load(name):
    return json.load(open(OUT / name, encoding="utf-8-sig"))  # chịu được tệp có BOM


def _h(p):
    return p["box"][3] - p["box"][1]


def _faint_small(preds, dedup_iou=0.3):
    """Khung nhỏ độ tin cậy thấp KHÔNG trùng với khung tin cậy cao.
    Khung mờ trùng khung chắc chắn thường chỉ là bản sao sau NMS, không phải người bị sót."""
    strong = [p["box"] for p in preds if p["conf"] >= CONF_T]
    return [p for p in preds
            if p["conf"] < CONF_T and _h(p) < SMALL_H * 1.5
            and not any(iou(p["box"], s) >= dedup_iou for s in strong)]


# ---- Các ý tưởng tính điểm (TV3 thêm hoặc sửa ở đây) ----
def score_A(preds):
    """A. Dự đoán 'mờ': số khung người nhỏ có 0,05 <= conf < ngưỡng."""
    return sum(1 for p in preds if p["conf"] < CONF_T and _h(p) < SMALL_H * 1.5)


def score_C(preds):
    """C. Cảnh có nhiều người nhỏ: số khung người nhỏ (mọi độ tin cậy)."""
    return sum(1 for p in preds if _h(p) < SMALL_H * 1.5)


def score_AC(preds):
    """A + C."""
    return score_A(preds) + 0.5 * score_C(preds)


def score_A2(preds):
    """A2. Như A nhưng bỏ khung mờ trùng khung tin cậy cao (IoU >= 0,3)."""
    return len(_faint_small(preds))


def score_A2w(preds):
    """A2w. Như A2 nhưng cộng độ tin cậy thay vì đếm (khung mờ 'gần ngưỡng' nặng ký hơn)."""
    return sum(p["conf"] for p in _faint_small(preds))


def score_C2(preds):
    """C2. Số khung người nhỏ đã phát hiện chắc chắn (conf >= ngưỡng): cảnh có người nhỏ."""
    return sum(1 for p in preds if p["conf"] >= CONF_T and _h(p) < SMALL_H * 1.5)


def score_A2C2(preds):
    """A2 + C2."""
    return score_A2(preds) + 0.5 * score_C2(preds)


# Chưa làm (cần chạy lại detector): B. imgsz=1280 hoặc SAHI, điểm = số người tìm thêm; D. CLIP tương tự.

SCORERS = {"A": score_A, "C": score_C, "AC": score_AC,
           "A2": score_A2, "A2w": score_A2w, "C2": score_C2, "A2C2": score_A2C2}
PROPOSED = "AC"  # Đã chốt 2026-11-30 theo dev_eval.json (19/20 @K, ổn định nhất ở @127)
PROPOSED_NAME = {"A": "Xếp hạng theo dự đoán người nhỏ độ tin cậy thấp",
                 "C": "Xếp hạng theo số người nhỏ dự đoán",
                 "AC": "Kết hợp dự đoán mờ và mật độ người nhỏ",
                 "A2": "Xếp hạng theo dự đoán người nhỏ độ tin cậy thấp, bỏ khung trùng",
                 "A2w": "Tổng độ tin cậy của dự đoán người nhỏ mờ, bỏ khung trùng",
                 "C2": "Xếp hạng theo số người nhỏ phát hiện chắc chắn",
                 "A2C2": "Kết hợp dự đoán mờ (bỏ khung trùng) và số người nhỏ chắc chắn"}


def rank(ids, preds, scorer):
    return sorted(ids, key=lambda i: (-scorer(preds[str(i)]), i))


def evaluate():
    sp, gt, pred = _load("splits.json"), _load("dev_gt.json"), _load("pred_dev.json")
    dev = sp["dev"]
    lab = {i: has_small_miss(gt[str(i)], pred[str(i)]) for i in dev}
    base = sum(lab.values())
    print(f"Tỷ lệ lỗi nền trên dev: {base}/{len(dev)} = {base/len(dev):.1%}")
    rnd = [sum(lab[i] for i in random.Random(s).sample(dev, K)) for s in range(100)]
    res = {"dev_rate": [base, len(dev)], "random_mean_at_k": sum(rnd) / len(rnd)}
    print(f"Ngẫu nhiên (100 seed) @K={K}: trung bình {res['random_mean_at_k']:.1f}/{K}")
    for name, f in SCORERS.items():
        r = rank(dev, pred, f)
        hit = sum(lab[i] for i in r[:K])
        hit50 = sum(lab[i] for i in r[:50])   # tham khảo: ổn định khi K lớn hơn
        res[name] = hit
        res[name + "@50"] = hit50
        print(f"Cách {name:5s} @K={K}: {hit:2d}/{K} = {hit/K:4.0%} | @50: {hit50}/50")
    json.dump(res, open(OUT / "dev_eval.json", "w", encoding="utf-8"), indent=1)


def select():
    sp, pred = _load("splits.json"), _load("pred_pool.json")
    top = rank(sp["pool"], pred, SCORERS[PROPOSED])[:K]
    json.dump({"method": PROPOSED, "name": PROPOSED_NAME[PROPOSED], "k": K, "ids": top},
              open(OUT / "proposed.json", "w"), indent=1)
    print("Đã chọn", len(top), "ảnh bằng cách", PROPOSED, "-> outputs/proposed.json")


if __name__ == "__main__":
    {"eval": evaluate, "select": select}[sys.argv[1]]()
