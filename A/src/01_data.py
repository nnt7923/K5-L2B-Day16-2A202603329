"""TV1 · Bước 2: tải COCO val2017, lọc ảnh có người, chia dev/pool, sinh data_manifest.csv.

Chạy:  python A/src/01_data.py
Đầu ra:
  outputs/splits.json   danh sách dev/pool + tên tệp ảnh (giao cho cả nhóm)
  outputs/dev_gt.json   nhãn người của DEV (giao cho TV3)
  data_manifest.csv     manifest nộp bài
Nhãn của POOL không xuất ra đây; TV2 chỉ đọc chúng ở bước verify, sau khi danh sách đã khóa.
"""
import csv, datetime, hashlib, json, random, urllib.request, zipfile
from config import (A_DIR, DATA, COCO_IMG, COCO_ANN, OUT, SPLIT_SEED, N_DEV, N_POOL,
                    PERSON_CAT, RIGHTS_CHECKER, sid)

URLS = {
    "val2017.zip": "http://images.cocodataset.org/zips/val2017.zip",
    "annotations_trainval2017.zip": "http://images.cocodataset.org/annotations/annotations_trainval2017.zip",
}
# Giấy phép Flickr của ảnh COCO (trường "license" của mỗi ảnh)
LICENSE_REF = {1: "CC-BY-NC-SA-2.0", 2: "CC-BY-NC-2.0", 3: "CC-BY-NC-ND-2.0", 4: "CC-BY-2.0",
               5: "CC-BY-SA-2.0", 6: "CC-BY-ND-2.0", 7: "No-known-copyright-restrictions",
               8: "US-Government-Work"}
SHARE = {1: "review", 2: "review", 3: "review", 4: "yes", 5: "yes", 6: "review", 7: "yes", 8: "yes"}

HEADER = ["sample_id", "source_name", "source_url", "source_version", "source_item_id",
          "access_date", "license_ref", "rights_status", "approved_use", "rights_checked_on",
          "rights_checked_by", "share_allowed", "transformations", "checksum", "role", "group_id"]


def download():
    DATA.mkdir(parents=True, exist_ok=True)
    for name, url in URLS.items():
        z = DATA / name
        if not z.exists():
            print("Đang tải", url)
            urllib.request.urlretrieve(url, z)
    if not COCO_IMG.exists():
        zipfile.ZipFile(DATA / "val2017.zip").extractall(DATA)
    if not COCO_ANN.exists():
        zipfile.ZipFile(DATA / "annotations_trainval2017.zip").extractall(DATA)


def md5(path):
    return hashlib.md5(path.read_bytes()).hexdigest() if path.exists() else ""


def main():
    download()
    from pycocotools.coco import COCO
    coco = COCO(str(COCO_ANN))
    img_ids = sorted(coco.getImgIds(catIds=[PERSON_CAT]))
    print("Ảnh có người:", len(img_ids))

    ids = img_ids[:]
    random.Random(SPLIT_SEED).shuffle(ids)
    dev, pool = sorted(ids[:N_DEV]), sorted(ids[N_DEV:N_DEV + N_POOL])

    OUT.mkdir(exist_ok=True)
    files = {str(i): coco.imgs[i]["file_name"] for i in dev + pool}
    json.dump({"seed": SPLIT_SEED, "dev": dev, "pool": pool, "files": files},
              open(OUT / "splits.json", "w"), indent=1)

    dev_gt = {str(i): [{"bbox": a["bbox"], "iscrowd": a["iscrowd"]}
                       for a in coco.loadAnns(coco.getAnnIds(imgIds=i, catIds=[PERSON_CAT]))]
              for i in dev}
    json.dump(dev_gt, open(OUT / "dev_gt.json", "w"))

    today = datetime.date.today().isoformat()
    with open(A_DIR / "data_manifest.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(HEADER)
        for role, lst in [("dev", dev), ("pool", pool)]:
            for i in lst:
                im = coco.imgs[i]
                lic = im["license"]
                known = lic in LICENSE_REF
                w.writerow([sid(i), "COCO", im["coco_url"], "val2017", im["file_name"], today,
                            LICENSE_REF.get(lic, "unknown"), "allowed" if known else "review",
                            "lab", today, RIGHTS_CHECKER, SHARE.get(lic, "review"), "none",
                            md5(COCO_IMG / im["file_name"]),
                            role if known else "excluded", "unknown"])
    print(f"dev={len(dev)} pool={len(pool)} -> outputs/splits.json, outputs/dev_gt.json, data_manifest.csv")


if __name__ == "__main__":
    main()
