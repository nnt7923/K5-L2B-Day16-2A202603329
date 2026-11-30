"""TV4 · Bước 5.1, 5.3, 7, 8.3: baseline, khóa danh sách, kết quả, minh họa.

Chạy:
  python A/src/04_results.py lock            -> outputs/locked_lists.json (rồi commit NGAY)
  python A/src/04_results.py report          -> evidence/selected.csv + bảng kết quả cho README
  python A/src/04_results.py draw <img_id>.. -> evidence/vd_<img_id>.jpg (chỉ ảnh share_allowed=yes)
"""
import csv, datetime, hashlib, json, random, sys
from config import A_DIR, OUT, EVIDENCE, COCO_IMG, COCO_ANN, K, BASELINE_SEED, PERSON_CAT, CONF_T, sid
from metrics import small_gt_boxes, small_misses


def lock():
    path = OUT / "locked_lists.json"
    if path.exists() and "--force" not in sys.argv:
        sys.exit("Đã khóa rồi. Không khóa lại (dùng --force nếu thật sự cần, và ghi lý do vào báo cáo).")
    sp = json.load(open(OUT / "splits.json"))
    prop = json.load(open(OUT / "proposed.json"))
    pool = sorted(sp["pool"])
    baseline = random.Random(BASELINE_SEED).sample(pool, K)
    assert prop["k"] == K and len(prop["ids"]) == K, "proposed phải có đúng K ảnh"
    assert set(prop["ids"]) <= set(pool), "proposed có ảnh ngoài pool"
    data = {"k": K, "baseline_seed": BASELINE_SEED, "baseline": baseline,
            "proposed_method": prop["method"], "proposed_name": prop["name"], "proposed": prop["ids"],
            "locked_at": datetime.datetime.now().isoformat(timespec="seconds")}
    path.write_text(json.dumps(data, indent=1))
    print("Đã khóa. sha256 =", hashlib.sha256(path.read_bytes()).hexdigest())
    print("=> git add A/outputs && git commit -m 'Khoa danh sach K anh' && git push  (TRƯỚC khi verify)")


def report():
    v = json.load(open(OUT / "verified.json"))
    with open(EVIDENCE / "selected.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["method", "rank", "sample_id", "verified", "reference"])
        for m in ["baseline", "proposed"]:
            for r, row in enumerate(v[m], 1):
                w.writerow([m, r, sid(row["img_id"]), str(row["verified"]).lower(), "outputs/verified.json"])
    b = sum(r["verified"] for r in v["baseline"]); nb = len(v["baseline"])
    p = sum(r["verified"] for r in v["proposed"]); np_ = len(v["proposed"])
    e, t = v["pool_rate"]["errors"], v["pool_rate"]["total"]
    diff = 100 * (p / np_ - b / nb)
    print("| Cách | Ảnh có lỗi / K | Tỷ lệ |\n|---|---|---|")
    print(f"| baseline (ngẫu nhiên, seed {BASELINE_SEED}) | {b}/{nb} | {b/nb:.0%} |")
    print(f"| proposed | {p}/{np_} | {p/np_:.0%} |")
    print(f"| **Chênh lệch** | | **{diff:+.0f} điểm phần trăm** |")
    print(f"\nTham chiếu: tỷ lệ lỗi trên toàn pool {e}/{t} = {e/t:.1%}")
    print("Đã ghi evidence/selected.csv")


def draw(ids):
    from PIL import Image, ImageDraw
    from pycocotools.coco import COCO
    share = {r["sample_id"]: r["share_allowed"]
             for r in csv.DictReader(open(A_DIR / "data_manifest.csv", encoding="utf-8"))}
    pred = json.load(open(OUT / "pred_pool.json"))
    coco = COCO(str(COCO_ANN))
    for i in map(int, ids):
        ok = share.get(sid(i)) == "yes"
        out_dir = EVIDENCE if ok else OUT / "private"
        out_dir.mkdir(exist_ok=True)
        anns = coco.loadAnns(coco.getAnnIds(imgIds=i, catIds=[PERSON_CAT]))
        im = Image.open(COCO_IMG / coco.imgs[i]["file_name"]).convert("RGB")
        d = ImageDraw.Draw(im)
        for p in pred[str(i)]:
            if p["conf"] >= CONF_T:
                d.rectangle(p["box"], outline=(40, 120, 255), width=2)          # xanh dương: dự đoán
        for g in small_gt_boxes(anns):
            d.rectangle(g, outline=(0, 200, 0), width=2)                       # xanh lá: người nhỏ (nhãn)
        for g in small_misses(anns, pred[str(i)]):
            d.rectangle(g, outline=(255, 0, 0), width=3)                       # đỏ: bị bỏ sót
        dst = out_dir / f"vd_{i}.jpg"
        im.save(dst)
        print(dst, "" if ok else "(CHƯA được phép chia sẻ, chỉ xem nội bộ)")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "draw":
        draw(sys.argv[2:])
    else:
        {"lock": lock, "report": report}[cmd]()
