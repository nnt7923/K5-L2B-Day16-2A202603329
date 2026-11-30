# Day 16 · Đề A · Tìm thêm ảnh có người nhỏ bị bỏ sót

Tìm thêm ảnh chứa người nhỏ mà mô hình đã bỏ sót. So sánh cách tìm của nhóm với chọn ngẫu nhiên. Đây là bài làm theo nhóm.

## Nộp bài theo 4 bước

1. Sao chép cả thư mục mẫu của đề A. Giữ nguyên tên tệp và tiêu đề cột CSV.
2. Mở `submission.json`. Điền mã nhóm vào `group_id` và cấu hình thử nghiệm vào mục `protocol`. Giữ nguyên `schema` và `track`. Đổi `status` thành `completed` nếu đã hoàn thành, hoặc `partial` nếu nộp phần đã làm. Với bài chạy lỗi, ghi bước lỗi, log và hướng sửa trong báo cáo.
3. Điền `data_manifest.csv` và các bảng trong `evidence/` rồi lưu CSV dạng UTF-8. Hoàn thành phần **Khung báo cáo nộp bài** bên dưới.
4. Chuẩn bị một link repo hoặc notebook mà người chấm có quyền xem. Đặt README, JSON và CSV cùng bài nộp. Nếu dùng notebook, đính kèm hoặc liên kết tới các tệp minh chứng từ notebook. Xem thông báo của Lab Coach về kênh nộp, thời hạn và ai cần gửi link.

## Cách làm và ghi kết quả

- Trong `protocol.target_failure`, định nghĩa người nhỏ và thế nào là một ca bỏ sót. Nếu dùng mô hình phát hiện, ghi phiên bản, ngưỡng tin cậy và ngưỡng IoU (độ chồng giữa hai khung bao) dùng để xác minh.
- Chọn cùng `K` ảnh từ cùng kho ứng viên cho hai cách. Dùng chọn ngẫu nhiên làm đối chứng. Tách tập dùng để phát triển phương pháp khỏi kho ứng viên. Nếu giả lập kho chưa gán nhãn, chỉ mở nhãn sau khi đã chốt danh sách.
- Điền `evidence/selected.csv`. Đặt `method=baseline` cho chọn ngẫu nhiên và `method=proposed` cho cách của nhóm. Đánh `rank` từ 1 đến `K` riêng cho mỗi cách. `verified=true` khi ảnh có lỗi mục tiêu đã xác minh, `false` khi đã kiểm và ảnh không có lỗi đó.
- Báo tỷ lệ ảnh có lỗi mục tiêu cho từng cách và mức chênh theo điểm phần trăm. Nếu đối chứng bằng 0, chỉ báo chênh lệch. Minh họa ít nhất **3 ảnh** đúng hoặc sai bằng tư liệu được phép chia sẻ.

## Các cột dễ nhầm

| Trường | Cách điền |
| --- | --- |
| `group_id` | Trong `submission.json` là mã **nhóm học viên**. Trong `data_manifest.csv` là mã **cảnh, chuyến, phiên thu hoặc người tham gia** dùng để gom mẫu liên quan. Dùng `unknown` khi chưa xác định. |
| `sample_id`, `source_item_id` | `sample_id` là mã nhóm đặt để nối manifest với các bảng minh chứng. `source_item_id` là mã mẫu tại nguồn. |
| `role` | `train` = huấn luyện, `dev` = phát triển, `pool` = kho ứng viên hoặc nguồn đang phân tích, `test` = kiểm tra độc lập, `excluded` = loại khỏi thử nghiệm. Mẫu trong danh sách đã chọn phải thuộc `pool`. Tách các nhóm mẫu liên quan khi chúng thuộc những tập cần độc lập. |
| Quyền sử dụng | Ghi nguồn, URL, giấy phép hoặc điều khoản dùng, mục đích dùng, ngày và người kiểm quyền. `rights_status` dùng `allowed`, `review` hoặc `blocked`. `share_allowed` dùng `yes`, `no` hoặc `review`. Đưa mẫu chưa rõ quyền dùng vào `excluded`. Chỉ chia sẻ tư liệu gốc khi có quyền chia sẻ. |
| `seed`, `reference` | `seed` là số nguyên để có thể lặp lại lựa chọn ngẫu nhiên. Dùng `null` cho cách chạy tất định. `reference` ghi vị trí bằng chứng đã kiểm trong báo cáo hoặc tệp được phép chia sẻ. Các cờ trong CSV dùng `true` hoặc `false`. |

## Ví dụ điền mẫu

Các ID, số liệu và nguồn dưới đây là dữ liệu giả lập. Khi nộp, thay bằng dữ liệu của nhóm.

`submission.json`

```json
{
  "schema": "day16-codex-v1",
  "group_id": "NHOM-DEMO",
  "track": "A",
  "status": "completed",
  "protocol": {
    "pool": "kho-demo-v1",
    "evaluation_unit": "image",
    "baseline": {
      "name": "Lấy mẫu ngẫu nhiên",
      "seed": 16
    },
    "proposed": {
      "name": "Tìm ảnh tương tự",
      "seed": null
    },
    "split_rule": "Tách tập dev khỏi kho ứng viên theo cảnh.",
    "verification_rule": "Đối chiếu nhãn gốc và dự đoán sau khi khóa danh sách. Ngưỡng tin cậy 0,30 và IoU 0,50.",
    "k": 2,
    "target_failure": "Ảnh có ít nhất một người cao dưới 32 px mà detector bỏ sót."
  }
}
```

`data_manifest.csv` minh họa một dòng. Thêm một dòng cho mỗi mẫu dùng trong các bảng minh chứng.

```csv
sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id
img-01,DuLieuDemo,https://example.org/day16-demo,v1,goc-01,2026-11-29,Giay-phep-demo,allowed,lab,2026-11-29,Nguoi-kiem-demo,no,none,,pool,scene-01
```

`evidence/selected.csv`

```csv
method,rank,sample_id,verified,reference
baseline,1,img-02,false,README.md
baseline,2,img-03,false,README.md
proposed,1,img-01,true,README.md
proposed,2,img-02,false,README.md
```

Kết quả ví dụ: đối chứng 0/2, cách của nhóm 1/2, chênh lệch **+50 điểm phần trăm**.

## Khung báo cáo nộp bài

Điền nội dung thật dưới từng mục sau.

### Vấn đề và nghiên cứu

**Phạm vi.** Ảnh có người trong COCO val2017. Detector là YOLOv8n, imgsz 640. Lỗi mục tiêu là ảnh có ít nhất một người (theo nhãn gốc) cao dưới 32 px mà không có dự đoán nào với conf ≥ 0,30 khớp được với IoU ≥ 0,50. Bài toán: với cùng K = 20 ảnh lấy từ cùng kho pool 1000 ảnh, cách tìm của nhóm phải tìm được nhiều ảnh lỗi hơn cách chọn ngẫu nhiên.

**Giả thuyết.** Mô hình thường vẫn "thấy lờ mờ" người nhỏ. Những người này tạo ra khung có độ tin cậy thấp (0,05 ≤ conf < 0,30) và bị cắt ở ngưỡng 0,30. Vì vậy, ảnh có nhiều khung người nhỏ độ tin cậy thấp, cùng với cảnh có nhiều người nhỏ, nhiều khả năng chứa người bị bỏ sót. Cách tìm chỉ cần dự đoán của mô hình, không cần nhãn của pool.

**Tài liệu đã đọc.**
- Akyon, Altinuc, Temizel (2022). *Slicing Aided Hyper Inference and Fine-tuning for Small Object Detection*. ICIP 2022, arXiv:2202.06934. Bài này cho thấy detector chạy ở độ phân giải gốc bỏ sót nhiều vật thể nhỏ, và cắt ô hoặc phóng to giúp tìm lại chúng. Nhóm dựa vào đây để chọn người nhỏ làm lỗi mục tiêu và đặt ý tưởng B (chạy lại ở 1280 hoặc SAHI) làm hướng mở rộng.
- Settles (2009). *Active Learning Literature Survey*. University of Wisconsin–Madison, Technical Report 1648. Bài này trình bày *uncertainty sampling*: ưu tiên mẫu mà mô hình không chắc chắn. Ý tưởng A áp dụng nguyên lý này: khung có conf nằm dưới ngưỡng là tín hiệu không chắc chắn.

**Phát triển trên dev.** Chỉ dùng nhãn dev (`outputs/dev_gt.json`), không đọc nhãn pool. Code ở [src/03_method.py](src/03_method.py), kết quả ở [outputs/dev_eval.json](outputs/dev_eval.json). "Khung nhỏ" là khung dự đoán cao dưới 48 px (1,5 × 32), nới rộng ra vì khung dự đoán có thể lệch so với nhãn.

| Cách | Điểm số của một ảnh | @20 | @50 | @100 | @127 |
|---|---|---|---|---|---|
| Ngẫu nhiên (trung bình 100 seed) | – | 4,9/20 | | | |
| A | số khung nhỏ có conf < 0,30 | 19/20 | 46/50 | 79/100 | 91/127 |
| C | số khung nhỏ, mọi conf | 19/20 | 45/50 | 83/100 | 91/127 |
| **AC (đã chốt)** | **A + 0,5·C** | **19/20** | **46/50** | **80/100** | **94/127** |
| A2 | như A, bỏ khung mờ trùng khung chắc chắn (IoU ≥ 0,3) | 19/20 | 46/50 | 78/100 | 91/127 |
| A2w | tổng conf các khung của A2 | 19/20 | 46/50 | 76/100 | 86/127 |
| C2 | số khung nhỏ có conf ≥ 0,30 | 17/20 | 43/50 | 70/100 | 78/127 |
| A2C2 | A2 + 0,5·C2 | 19/20 | 45/50 | 80/100 | 93/127 |

Tỷ lệ lỗi nền trên dev là 127/500 = 25,4%. Cột @127 lấy K bằng đúng số ảnh lỗi trong dev.

**Lý do chọn AC.** Ở K = 20, sáu cách hòa nhau ở 19/20 (95%), nên K = 20 không đủ để phân biệt chúng. Nhóm chọn AC vì cách này không thua ở @20 và @50, và cao nhất ở @127. Như vậy thứ hạng ít phụ thuộc vào việc chọn K. AC cũng kết hợp hai tín hiệu bổ sung cho nhau: dự đoán mờ (A) và cảnh có nhiều người nhỏ (C). Bỏ khung trùng (A2) không cải thiện kết quả nên nhóm không dùng. AC là cách tất định (seed = null). Hàm điểm được chốt và commit (`fbe62ad`) **trước khi** chạy trên pool. Sau đó nhóm không sửa hàm nữa.

**Lưu ý.** Dev chỉ có 500 ảnh và các cách chênh nhau vài ảnh, nên thứ tự giữa A, C và AC có thể đổi trên pool.

### Dữ liệu và quyền sử dụng

**Nguồn và lý do chọn.** Nhóm dùng COCO val2017 (https://cocodataset.org, 5.000 ảnh). Bộ này có sẵn khung bao người do con người gán nên xác minh được tự động. Nó có nhiều người nhỏ, và các detector YOLO công khai không huấn luyện trên tập val. Nhóm không tự thu dữ liệu và không dùng dữ liệu diễn cảnh hay mô phỏng.

**Cách chọn và chia tập** (`A/src/01_data.py`):
- Lọc ảnh có ít nhất một nhãn `person` (category_id = 1): **2.693 ảnh**.
- Xáo trộn với seed 16 rồi lấy **500 ảnh `dev`** (phát triển cách tìm, được xem nhãn) và **1.000 ảnh `pool`** (kho ứng viên). 1.193 ảnh còn lại không dùng và không đưa vào manifest. Dev và pool không trùng ảnh nào.
- Nhãn pool không được xuất ra khi phát triển. `03_method.py` chỉ đọc `outputs/dev_gt.json`. Lệnh `verify` tự dừng nếu chưa có `outputs/locked_lists.json`.
- Tham khảo trên dev (không tính trên pool để tránh lộ nhãn): 140/500 ảnh có ít nhất một người nhỏ (cao dưới 32 px, `iscrowd = 0`), gồm 441 trên tổng 2.074 người.

**Quyền sử dụng:**
- Nhãn COCO dùng giấy phép CC BY 4.0. Ảnh lấy từ Flickr, mỗi ảnh có giấy phép CC riêng (trường `license`), được ghi ở cột `license_ref` của `data_manifest.csv`.
- Pool gồm: CC-BY-NC-SA 314, CC-BY-NC-ND 259, CC-BY 175, CC-BY-NC 125, CC-BY-SA 75, CC-BY-ND 51, No known copyright restrictions 1.
- Mục đích dùng là bài lab (`approved_use = lab`), nên mọi ảnh đều để `rights_status = allowed`. `share_allowed = yes` chỉ đặt cho các giấy phép cho phép chia sẻ lại khi ghi nguồn (CC BY, CC BY-SA, No known copyright restrictions): 251/1.000 ảnh pool. Các giấy phép NC/ND để `review`. Ảnh minh họa trong báo cáo chỉ lấy từ ảnh `yes`, ghi tác giả và giấy phép, và không vẽ khung lên ảnh ND.
- Repo không chứa ảnh gốc, chỉ có code tải và mã ảnh. Cột `checksum` (MD5) giúp kiểm tra lại đúng tệp ảnh.
- Mô hình YOLOv8 (Ultralytics) dùng giấy phép AGPL-3.0, chỉ dùng để suy luận trong bài lab.

**Giới hạn:**
- COCO không có mã cảnh hay chuyến chụp, nên `group_id = unknown`. Vẫn có thể có ảnh gần giống nhau nằm ở cả dev và pool.
- Nhãn COCO có thể thiếu người rất nhỏ hoặc có khung lệch. Những ca này được ghi trong mục "Phân tích lỗi".
- Ngưỡng 32 px tính trên độ phân giải gốc (ảnh khoảng 640 px).
- Tất cả là ảnh Flickr chụp thường ngày, không đại diện cho camera giám sát hay ảnh từ drone.

### Cài đặt và chạy lại

**Môi trường.** Python 3.14.7, ultralytics 8.4.215, torch 2.15.0 (bản CPU), pycocotools 2.0.11, pillow 13.0.0. Phiên bản chính thức của lần chạy nộp bài là dòng `ultralytics ... | torch ... | model ...` do `02_detect_verify.py detect` in ra; nếu chạy trên Colab thì ghi lại phiên bản ở đó. Lần chạy `detect` cho 1500 ảnh in ra: `ultralytics 8.4.215 | torch 2.15.0+cpu | model yolov8n.pt` (chạy bằng CPU).

**Cài đặt** (ở thư mục gốc repo):

```
pip install -r requirements.txt
```

**Cấu hình** (`A/src/config.py`, đã chốt, không tự ý đổi):

| Tham số | Giá trị | Ý nghĩa |
| --- | --- | --- |
| `SPLIT_SEED` | 16 | seed chia tập |
| `N_DEV`, `N_POOL` | 500, 1000 | số ảnh dev và pool |
| `MODEL` | `yolov8n.pt` | detector (ultralytics tự tải trọng số lần đầu) |
| `IMGSZ` | 640 | kích thước ảnh đưa vào detector |
| `CONF_SAVE` | 0,05 | lưu cả dự đoán tin cậy thấp |
| `CONF_T` | 0,30 | ngưỡng tin cậy khi xác minh |
| `IOU_T` | 0,50 | ngưỡng IoU khi xác minh |
| `SMALL_H` | 32 | người nhỏ: khung nhãn gốc cao dưới 32 px |
| `K`, `BASELINE_SEED` | 20, 16 | số ảnh chọn, seed đối chứng |

**Thứ tự lệnh** (chi tiết và người phụ trách trong `A/src/README.md`):

```
python A/src/01_data.py                    # TV1: chia tập, manifest
python A/src/02_detect_verify.py detect    # TV2: dự đoán trên dev và pool
python A/src/03_method.py eval             # TV3: so các cách chấm điểm trên dev
python A/src/03_method.py select           # TV3: chọn K ảnh, tạo proposed.json
python A/src/04_results.py lock            # TV4: khóa danh sách, commit và push ngay
python A/src/02_detect_verify.py verify    # TV2: mở nhãn pool, xác minh
python A/src/04_results.py report          # TV4: bảng kết quả, selected.csv
```

Lệnh `verify` tự dừng nếu chưa có `outputs/locked_lists.json`, nên không thể mở nhãn pool trước khi khóa. Dữ liệu COCO và tệp `.pt` nằm ngoài repo (`data/`, bị `.gitignore`).

**Bước chạy lại khi demo.** Chạy lại detector trên một ảnh dev và vẽ khung (đỏ là người nhỏ bị bỏ sót, xanh lá là người nhỏ được phát hiện, xanh dương là dự đoán từ 0,30):

```
python A/src/demo_one_image.py 364884
```

Ảnh ra ở `A/outputs/private/demo_<img_id>.jpg` (không push). Lệnh chỉ nhận ảnh dev, nên không mở nhãn pool trước khi khóa danh sách. Sau khi khóa, `python A/src/04_results.py draw <img_id>` vẽ ảnh pool.

### Đối chứng và kết quả

[Nêu đối chứng, điều kiện so sánh, bảng kết quả, đơn vị đếm và đường dẫn tới bằng chứng. Ghi tử số và mẫu số với các tỷ lệ.]

### Phân tích lỗi và bước tiếp theo

[Mô tả ít nhất một ca sai hoặc một giới hạn của phương pháp. Nêu cách xử lý hoặc cách kiểm chứng tiếp.]

### Demo và đóng góp

[Ghi mỗi thành viên làm gì, bước đã demo và lời giải thích một ca sai. Nếu có thử thách bổ sung, dẫn tới phần minh chứng.]
