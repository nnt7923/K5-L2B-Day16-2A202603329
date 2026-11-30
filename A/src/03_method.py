"""TV3 · Bước 4 và 5.2: phát triển cách tìm trên DEV, rồi chọn top-K từ POOL.

Chạy:
  python A/src/03_method.py eval     -> so các cách tính điểm trên dev (outputs/dev_eval.json)
  python A/src/03_method.py select   -> outputs/proposed.json (top-K trên pool)
Quy tắc: file này chỉ được đọc nhãn DEV (outputs/dev_gt.json), không bao giờ đọc nhãn pool.
"""
import json, random, sys
from config import OUT, K, SMALL_H, CONF_T
from metrics import has_small_miss


def _h(p):
    return p["box"][3] - p["box"][1]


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


# TODO (TV3): B. chạy lại imgsz=1280 hoặc SAHI, điểm = số người tìm thêm; D. CLIP tương tự.

SCORERS = {"A": score_A, "C": score_C, "AC": score_AC}
PROPOSED = "A"   # TODO: chốt sau khi chạy eval trên dev
PROPOSED_NAME = {"A": "Xếp hạng theo dự đoán người nhỏ độ tin cậy thấp",
                 "C": "Xếp hạng theo số người nhỏ dự đoán",
                 "AC": "Kết hợp dự đoán mờ và mật độ người nhỏ"}


def rank(ids, preds, scorer):
    return sorted(ids, key=lambda i: (-scorer(preds[str(i)]), i))


def evaluate():
    sp = json.load(open(OUT / "splits.json"))
    gt = json.load(open(OUT / "dev_gt.json"))
    pred = json.load(open(OUT / "pred_dev.json"))
    dev = sp["dev"]
    lab = {i: has_small_miss(gt[str(i)], pred[str(i)]) for i in dev}
    base = sum(lab.values())
    print(f"Tỷ lệ lỗi nền trên dev: {base}/{len(dev)} = {base/len(dev):.1%}")
    rnd = [sum(lab[i] for i in random.Random(s).sample(dev, K)) for s in range(100)]
    res = {"dev_rate": [base, len(dev)], "random_mean_at_k": sum(rnd) / len(rnd)}
    print(f"Ngẫu nhiên (100 seed) @K={K}: trung bình {res['random_mean_at_k']:.1f}/{K}")
    for name, f in SCORERS.items():
        hit = sum(lab[i] for i in rank(dev, pred, f)[:K])
        res[name] = hit
        print(f"Cách {name:3s} @K={K}: {hit}/{K} = {hit/K:.0%}")
    json.dump(res, open(OUT / "dev_eval.json", "w"), indent=1)


def select():
    sp = json.load(open(OUT / "splits.json"))
    pred = json.load(open(OUT / "pred_pool.json"))
    top = rank(sp["pool"], pred, SCORERS[PROPOSED])[:K]
    json.dump({"method": PROPOSED, "name": PROPOSED_NAME[PROPOSED], "k": K, "ids": top},
              open(OUT / "proposed.json", "w"), indent=1)
    print("Đã chọn", len(top), "ảnh bằng cách", PROPOSED, "-> outputs/proposed.json")


if __name__ == "__main__":
    {"eval": evaluate, "select": select}[sys.argv[1]]()
