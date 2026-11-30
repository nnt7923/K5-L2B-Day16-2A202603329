# TV2 · Bản nháp phần lỗi do nhãn và detector (cho mục "Phân tích lỗi")

Trạng thái: **khung**. Các mục đánh dấu `[CHỜ KẾT QUẢ]` chỉ điền được sau khi chạy `detect` và `verify`. Không điền số liệu khi chưa đo.

## 1. Định nghĩa lỗi đang dùng (lấy từ `metrics.py` và `config.py`)

Một ảnh là ca dương khi có ít nhất một người nhỏ bị bỏ sót, tức:
- khung nhãn `person` có chiều cao nhỏ hơn 32 px, không phải vùng `iscrowd`;
- và không có dự đoán nào với độ tin cậy từ 0,30 có IoU từ 0,50 với khung nhãn đó.

## 2. Giới hạn của cách xác minh (suy ra từ code, có thể nêu ngay)

1. **Không có cận dưới cho chiều cao.** Khung nhãn rất nhỏ (vài pixel) vẫn được tính là "người nhỏ", dù detector khó có thể thấy được. Có thể làm tăng số ca dương không đáng kể.
2. **Khớp không một-một.** Một dự đoán có thể "cứu" nhiều khung nhãn chồng nhau. Trong cảnh đông người, điều này làm giảm số ca bỏ sót được đếm.
3. **Chỉ xét chiều cao.** Người bị che một phần nhưng khung nhãn thấp dưới 32 px cũng được tính là người nhỏ, dù lỗi thật sự là do che khuất, không phải do kích thước.
4. **Nhãn COCO không hoàn hảo.** Người rất nhỏ hoặc ở xa có thể thiếu nhãn, hoặc khung lệch. Nhãn thiếu làm ảnh bị đếm là không có lỗi; khung lệch làm IoU thấp và đếm thành bỏ sót.
5. **Detector nhỏ.** `yolov8n` ở `imgsz=640` vốn yếu với vật thể nhỏ, nên tỷ lệ lỗi toàn pool có thể cao. Đây là điều kiện của đề, không phải lỗi mã.
6. **Cùng detector cho chọn và xác minh.** Nếu cách chọn của nhóm dùng tín hiệu từ chính YOLO này, kết quả chỉ chứng minh khả năng chọn dữ liệu, không chứng minh recall tăng sau huấn luyện.

## 3. Việc cần làm sau khi có dữ liệu `[CHỜ KẾT QUẢ]`

- [ ] Ghi phiên bản thư viện mà `detect` in ra và đối chiếu mục "Cài đặt và chạy lại".
- [ ] Ghi tỷ lệ lỗi toàn pool (`pool_rate` trong `verified.json`): `[CHỜ KẾT QUẢ]` ảnh lỗi trên 1000.
- [ ] Dùng `python A/src/04_results.py draw <img_id>` kiểm bằng mắt 5 đến 10 ca. Ghi mỗi ca một dòng:

| img_id | Phân loại | Kết luận | Ghi chú |
| --- | --- | --- | --- |
| `[CHỜ KẾT QUẢ]` | nhãn thiếu / khung lệch / detector bỏ sót thật / cách chọn sai | | |

- [ ] Chọn ít nhất một ca do nhãn COCO sai hoặc thiếu để minh họa.
- [ ] Với ảnh minh họa, nhờ TV1 kiểm lại quyền chia sẻ (`share_allowed`) trước khi push.
- [ ] Nếu phát hiện nhãn sai ảnh hưởng nhiều đến số liệu, ghi rõ trong báo cáo và đề xuất kiểm tay lại.
