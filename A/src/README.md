# Code đề A: thứ tự chạy

Cài: `pip install -r requirements.txt` (chạy ở thư mục gốc repo). Mọi cấu hình nằm ở `config.py`, đã chốt thì không tự ý đổi.

| # | Lệnh | Phụ trách | Đầu ra |
|---|---|---|---|
| 1 | `python A/src/01_data.py` | TV1 | `outputs/splits.json`, `outputs/dev_gt.json`, `data_manifest.csv` |
| 2 | `python A/src/02_detect_verify.py detect` | TV2 | `outputs/pred_dev.json`, `outputs/pred_pool.json` |
| 3 | `python A/src/03_method.py eval` (lặp lại khi thử ý tưởng) | TV3 | `outputs/dev_eval.json` |
| 4 | `python A/src/03_method.py select` | TV3 | `outputs/proposed.json` |
| 5 | `python A/src/04_results.py lock` → **commit + push ngay** | TV4 | `outputs/locked_lists.json` |
| 6 | `python A/src/02_detect_verify.py verify` | TV2 | `outputs/verified.json` |
| 7 | `python A/src/04_results.py report` | TV4 | `evidence/selected.csv`, bảng kết quả |
| 8 | `python A/src/04_results.py draw <img_id> ...` | TV4 (TV1 kiểm quyền) | `evidence/vd_<id>.jpg` |

Quy tắc:
- `03_method.py` chỉ đọc nhãn **dev**. Lệnh `verify` tự dừng nếu chưa có `locked_lists.json`.
- Dữ liệu COCO tải vào `data/` (đã .gitignore). Không push ảnh COCO hay tệp `.pt`.
- Ảnh minh họa không có `share_allowed=yes` sẽ được lưu vào `outputs/private/` (không push).
- Mỗi người làm trên nhánh riêng (`tv1-data`, `tv2-detect`, `tv3-method`, `tv4-results`), rồi tạo pull request vào `main`.
