"""Cấu hình chung cho cả nhóm. Chốt ở buổi khởi động, sau đó KHÔNG tự ý đổi."""
from pathlib import Path

A_DIR = Path(__file__).resolve().parents[1]        # thư mục A/
REPO = A_DIR.parent
DATA = A_DIR / "data"                              # A/data/, bị .gitignore
COCO_IMG = DATA / "val2017"
COCO_ANN = DATA / "annotations" / "instances_val2017.json"
OUT = A_DIR / "outputs"
EVIDENCE = A_DIR / "evidence"

# --- Chia tập (TV1) ---
SPLIT_SEED = 16
N_DEV, N_POOL = 500, 1000
RIGHTS_CHECKER = "TV1-Lê Hoàng Đức"                      # TODO: tên người kiểm quyền

# --- Định nghĩa lỗi và detector (TV2) ---
PERSON_CAT = 1          # category_id của person trong COCO
MODEL = "yolov8n.pt"
IMGSZ = 640
CONF_SAVE = 0.05        # lưu cả dự đoán độ tin cậy thấp
CONF_T = 0.30           # ngưỡng tin cậy khi xác minh
IOU_T = 0.50            # ngưỡng IoU khi xác minh
SMALL_H = 32            # người nhỏ: khung nhãn gốc cao < 32 px

# --- So sánh (TV3, TV4) ---
K = 20
BASELINE_SEED = 16


def sid(img_id) -> str:
    """sample_id dùng chung cho manifest và selected.csv."""
    return f"img-{int(img_id):012d}"
