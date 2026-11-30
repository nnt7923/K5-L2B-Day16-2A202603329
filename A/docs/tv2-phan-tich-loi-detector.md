# TV2 · Phân tích lỗi do nhãn và detector (cho mục "Phân tích lỗi")

Nguồn số liệu: **chỉ tập dev** (nhãn dev đã mở cho cả nhóm). Nhãn pool chưa được mở. Phần `[CHỜ KẾT QUẢ]` điền sau khi danh sách khóa và `verify` chạy xong.

Cấu hình: `yolov8n.pt`, `imgsz=640`, xác minh với `CONF_T=0,30`, `IOU_T=0,50`, người nhỏ là khung nhãn cao dưới 32 px, bỏ vùng `iscrowd`. Môi trường: ultralytics 8.4.215, torch 2.15.0+cpu.

## 1. Detector bỏ sót nhiều người nhỏ (đo trên dev)

| Chỉ số | Giá trị |
| --- | --- |
| Ảnh dev có ít nhất một người nhỏ bị bỏ sót | 127/500 = 25,4% |
| Người nhỏ trong nhãn dev | 441 |
| Người nhỏ bị bỏ sót | 357/441 = 81,0% |
| Bị bỏ sót nhưng có dự đoán tin cậy 0,05 đến dưới 0,30 khớp IoU 0,50 | 114/357 = 31,9% |

Theo chiều cao khung nhãn:

| Chiều cao | Bị bỏ sót / tổng |
| --- | --- |
| dưới 10 px | 43/43 (100%) |
| 10 đến dưới 20 px | 148/165 (89,7%) |
| 20 đến dưới 32 px | 166/233 (71,2%) |

Nhận xét:
- Càng nhỏ càng bị bỏ sót; mọi người dưới 10 px đều bị bỏ sót. Với `yolov8n` ở `imgsz=640`, người cao dưới 10 px gần như không thể phát hiện, nên số ca dương phụ thuộc nhiều vào việc đề không đặt cận dưới cho chiều cao.
- Gần một phần ba lần bỏ sót có sẵn một dự đoán độ tin cậy thấp đúng chỗ. Đây là tín hiệu mà cách tìm của nhóm (tin cậy thấp, bất đồng giữa mô hình) có thể khai thác.

## 2. Kiểm bằng mắt 5 ca dev (`demo_one_image.py`)

Hình lưu ở `A/outputs/private/` (không push). Đỏ là người nhỏ bị bỏ sót, xanh lá là người nhỏ được phát hiện, xanh dương là dự đoán từ 0,30, xám là dự đoán dưới 0,30.

| img_id | Bỏ sót / người nhỏ | Quan sát | Phân loại |
| --- | --- | --- | --- |
| 364884 | 11/12 | Khán giả rất nhỏ xếp dọc đường trượt; detector có 51 dự đoán nhưng chỉ 3 từ 0,30 | detector bỏ sót thật (cảnh đông, người nhỏ) |
| 158548 | 11/11 | Người ở xa trên bãi cỏ, chỉ vài pixel; 2 người ở gần được phát hiện | detector bỏ sót thật (người ở xa) |
| 377393 | 10/10 | Ảnh chụp từ trên cao xuống bãi biển; người chỉ vài pixel; 0 dự đoán từ 0,30 | detector bỏ sót thật, gần như không thể phát hiện |
| 328430 | 9/10 | Người trong khán đài sau hàng rào; khung nhãn rất nhỏ | detector bỏ sót; một số khung khó xác nhận bằng mắt |
| 243034 | 9/9 | Cảnh đêm, các khung nằm trong vùng tối và phản chiếu nước | detector bỏ sót; nhiều khung khó xác nhận bằng mắt |

**Về nhãn COCO sai:** trong 5 ca này tôi **chưa tìm được ca nhãn sai rõ ràng** (ví dụ khung rõ ràng không chứa người). Có hai ca (328430, 243034) khung nhãn nằm trong vùng tối hoặc bị che mà mắt thường không xác nhận được có người hay không. Đó chỉ là nghi ngờ, không phải kết luận. Cần xem thêm ca nữa, đặc biệt trên pool sau khi khóa, trước khi nêu ca nhãn sai trong báo cáo.

## 3. Giới hạn của cách xác minh (suy ra từ code, có thể nêu ngay)

1. **Không có cận dưới cho chiều cao.** Khung nhãn vài pixel vẫn là "người nhỏ" và mặc nhiên bị bỏ sót (xem 43/43 ở trên).
2. **Khớp không một-một.** Một dự đoán có thể "cứu" nhiều khung nhãn chồng nhau, nên cảnh đông có thể bị đếm thiếu số ca bỏ sót.
3. **Chỉ xét chiều cao.** Người bị che một phần nhưng khung nhãn thấp dưới 32 px cũng được tính là người nhỏ, dù nguyên nhân là che khuất.
4. **Nhãn COCO không hoàn hảo.** Người rất nhỏ có thể thiếu nhãn hoặc khung lệch. Nhãn thiếu làm ảnh bị đếm là không có lỗi; khung lệch làm IoU thấp và bị đếm thành bỏ sót.
5. **Detector nhỏ.** `yolov8n` ở `imgsz=640` vốn yếu với vật thể nhỏ, nên tỷ lệ lỗi cao là điều kiện của đề, không phải lỗi mã.
6. **Cùng detector cho chọn và xác minh.** Nếu cách chọn dùng tín hiệu từ chính YOLO này, kết quả chỉ chứng minh khả năng chọn dữ liệu, không chứng minh recall tăng sau huấn luyện.

## 4. Kết quả xác minh trên pool (sau khi khóa danh sách)

Danh sách khóa ở commit `cec8831` (`locked_lists.json`, `locked_at` 2026-11-30T10:41:04, K=20, baseline seed 16, proposed là cách `AC`). `02_detect_verify.py verify` chạy sau khi danh sách đã nằm trên `main`; kết quả ở `A/outputs/verified.json`.

| Cách | Ảnh có lỗi / K | Tỷ lệ |
| --- | --- | --- |
| baseline (ngẫu nhiên, seed 16) | 4/20 | 20% |
| proposed (`AC`) | 15/20 | 75% |
| Chênh lệch | | +55 điểm phần trăm |

Tham chiếu: tỷ lệ lỗi trên toàn pool là 225/1000 = 22,5%, nên chọn ngẫu nhiên kỳ vọng khoảng 22,5%; baseline seed 16 ra 20%.

## 5. Kiểm bằng mắt 8 ca của pool

Dùng cùng cách vẽ với `04_results.py draw` (xanh dương là dự đoán từ 0,30, xám là dự đoán dưới 0,30, đỏ là người nhỏ bị bỏ sót, xanh lá là người nhỏ đã được phát hiện), ghi ra ngoài repo.

**5 ca proposed bị sai** (đều không có người nhỏ bị bỏ sót):

| img_id | Người nhỏ trong nhãn / bị bỏ sót | Quan sát | Phân loại |
| --- | --- | --- | --- |
| 57672 | 1 / 0 | Đội chèo thuyền đông người; detector có 13 dự đoán từ 0,30 và đã phát hiện người nhỏ duy nhất | cách chọn nhầm: cảnh đông kích hoạt tín hiệu nhưng người nhỏ lại được phát hiện |
| 36494 | 0 / 0 | Quán cà phê đông, 14 nhãn người đều cao từ 32 px | cách chọn nhầm: cảnh đông người lớn |
| 439180 | 0 / 0 | 14 nhãn người, không có người nhỏ | cách chọn nhầm: cảnh đông người lớn |
| 570688 | 0 / 0 | 14 nhãn người, không có người nhỏ | cách chọn nhầm: cảnh đông người lớn |
| 97988 | 0 / 0 | 13 nhãn người, không có người nhỏ | cách chọn nhầm: cảnh đông người lớn |

Cả 5 ca sai có 11 đến 14 nhãn người nhưng gần như không có người cao dưới 32 px. Cách `AC` bị kéo về các cảnh đông người lớn, thay vì người nhỏ.

**3 ca proposed đúng:**

| img_id | Người nhỏ trong nhãn / bị bỏ sót | Quan sát |
| --- | --- | --- |
| 39405 | 9 / 8 | cảnh đông, nhiều người nhỏ bị bỏ sót |
| 5586 | 9 / 9 | 5 dự đoán từ 0,30; toàn bộ người nhỏ bị bỏ sót |
| 427997 | 10 / 10 | khán giả sân tennis ở khán đài; 2 dự đoán từ 0,30, 10 người nhỏ bị bỏ sót; khung nhãn trông hợp lý |

**Về nhãn COCO sai hoặc thiếu:** trong 8 ca không có ca nhãn sai rõ ràng (khung không chứa người). Ở ảnh 427997 phần khán đài phía trên có rất nhiều người nhưng chỉ một phần nhỏ có khung nhãn, tức nhãn thưa trong vùng đông người xa. Điều này làm số ca bỏ sót bị đếm thiếu, không làm tăng ca sai. Cần kiểm thêm trước khi kết luận về chất lượng nhãn.

## 6. Còn lại

- [ ] Nhờ TV1 kiểm lại quyền chia sẻ của 3 ảnh minh họa mà TV4 chọn trước khi push (ảnh có `share_allowed=review` không được push).
- [ ] Nếu nhóm muốn giảm ca sai: thêm đặc trưng loại cảnh đông người lớn vào cách chọn. Việc này sẽ đổi `proposed.json`, nên chỉ làm được nếu cả nhóm chấp nhận khóa lại (ghi lý do vào báo cáo).
