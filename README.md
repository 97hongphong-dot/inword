# Batch Word Printer

Ứng dụng desktop đơn giản để chọn nhiều file Word, hiển thị danh sách đã chọn, chọn máy in và in hàng loạt.

## Yêu cầu

- Python 3 (có sẵn `tkinter`).
- LibreOffice/soffice để in file Word trên Linux.
- CUPS (`lpstat`) để liệt kê máy in.

## Chạy ứng dụng

```bash
python app.py
```

## Ghi chú

- Ứng dụng dùng lệnh `soffice --headless --pt <printer> <file>` để in.
- Nếu không tìm thấy LibreOffice, ứng dụng sẽ báo lỗi và dừng in.
