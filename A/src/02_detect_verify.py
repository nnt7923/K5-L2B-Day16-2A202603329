"""TV2 · Bước 3 và 6: chạy detector, rồi xác minh SAU KHI danh sách đã khóa.

Chạy:
  python A/src/02_detect_verify.py detect   -> outputs/pred_dev.json, outputs/pred_pool.json
  python A/src/02_detect_verify.py verify   -> outputs/verified.json (cần outputs/locked_lists.json)
"""
import json, sys
from config import COCO_IMG, COCO_ANN, OUT, MODEL, IMGSZ, CONF_SAVE, PERSON_CAT
from metrics import small_misses


def detect():
    from ultralytics import YOLO
    import ultralytics, torch
    print("ultralytics", ultralytics.__version__, "| torch", torch.__version__, "| model", MODEL)
    sp = json.load(open(OUT / "splits.json", encoding="utf-8-sig"))  # utf-8-sig: chịu được tệp có BOM
    model = YOLO(MODEL)
    for role in ["dev", "pool"]:
        preds = {}
        for n, i in enumerate(sp[role], 1):
            r = model.predict(str(COCO_IMG / sp["files"][str(i)]), conf=CONF_SAVE, classes=[0],
                              imgsz=IMGSZ, verbose=False)[0]
            preds[str(i)] = [{"box": [round(float(v), 1) for v in b], "conf": round(float(c), 4)}
                             for b, c in zip(r.boxes.xyxy.cpu().tolist(), r.boxes.conf.cpu().tolist())]
            if n % 100 == 0:
                print(role, n, "/", len(sp[role]))
        json.dump(preds, open(OUT / f"pred_{role}.json", "w"))
        print("Đã lưu", OUT / f"pred_{role}.json")


def verify():
    lock = OUT / "locked_lists.json"
    if not lock.exists():
        sys.exit("DỪNG: chưa có outputs/locked_lists.json. Phải khóa danh sách (04_results.py lock) trước khi mở nhãn pool.")
    L = json.load(open(lock, encoding="utf-8-sig"))
    sp = json.load(open(OUT / "splits.json", encoding="utf-8-sig"))
    pred = json.load(open(OUT / "pred_pool.json", encoding="utf-8-sig"))
    from pycocotools.coco import COCO
    coco = COCO(str(COCO_ANN))

    def anns(i):
        return coco.loadAnns(coco.getAnnIds(imgIds=int(i), catIds=[PERSON_CAT]))

    res = {"locked_at": L["locked_at"]}
    for m in ["baseline", "proposed"]:
        res[m] = []
        for i in L[m]:
            miss = small_misses(anns(i), pred[str(i)])
            res[m].append({"img_id": i, "verified": len(miss) > 0, "n_small_missed": len(miss)})
    # Tỷ lệ lỗi trên toàn pool = kỳ vọng của chọn ngẫu nhiên (dùng để giải thích kết quả)
    n_err = sum(len(small_misses(anns(i), pred[str(i)])) > 0 for i in sp["pool"])
    res["pool_rate"] = {"errors": n_err, "total": len(sp["pool"])}
    json.dump(res, open(OUT / "verified.json", "w"), indent=1)
    for m in ["baseline", "proposed"]:
        print(m, sum(r["verified"] for r in res[m]), "/", len(res[m]))
    print("Toàn pool:", n_err, "/", len(sp["pool"]))


if __name__ == "__main__":
    {"detect": detect, "verify": verify}[sys.argv[1]]()
