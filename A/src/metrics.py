"""Hàm kiểm lỗi dùng chung (TV2 viết, TV3 dùng trên dev, TV2 dùng trên pool)."""
from config import SMALL_H, CONF_T, IOU_T


def iou(a, b):
    """IoU của hai khung xyxy."""
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    ua = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / ua if ua > 0 else 0.0


def small_gt_boxes(anns, h_max=SMALL_H):
    """Khung người nhỏ trong nhãn gốc (xyxy), bỏ vùng iscrowd."""
    out = []
    for a in anns:
        if a.get("iscrowd", 0):
            continue
        x, y, w, h = a["bbox"]
        if h < h_max:
            out.append([x, y, x + w, y + h])
    return out


def small_misses(anns, preds, h_max=SMALL_H, conf_t=CONF_T, iou_t=IOU_T):
    """Các người nhỏ không có dự đoán nào (conf >= conf_t) khớp với IoU >= iou_t."""
    P = [p["box"] for p in preds if p["conf"] >= conf_t]
    return [g for g in small_gt_boxes(anns, h_max)
            if not any(iou(g, p) >= iou_t for p in P)]


def has_small_miss(anns, preds, **kw):
    """Ảnh có lỗi mục tiêu = có ít nhất 1 người nhỏ bị bỏ sót."""
    return len(small_misses(anns, preds, **kw)) > 0
