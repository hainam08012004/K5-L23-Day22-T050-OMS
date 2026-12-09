# Báo cáo cá nhân Day 22 OMS

## Phần việc phụ trách

- **Họ tên:** Nguyễn Thành Đạt (`2A202603258`)
- **Vai trò:** Annotator C — Nhóm T050 (Con sói đầu đàn)
- **Phạm vi công việc:**
  - Lượt 1: Rà soát và sửa toàn bộ prelabel lỗi (`work_noisy.xml`) trên 10 ảnh `d22_wb11.jpg`–`d22_wb20.jpg`.
  - Lượt 2 (gán độc lập): Gán lại OMS và Pose 17 điểm trên `d22_wb08.jpg`.

## Đóng góp và kiểm chéo

- Sửa các lỗi trọng yếu trong prelabel `w11`–`w20`:
  - `d22_wb11.jpg`: sửa `S1` → `S3` và bổ sung người lớn bị sót ở `S5`.
  - `d22_wb12.jpg`, `d22_wb13.jpg`: đổi thùng carton từ `person` sang `item`, bổ sung `belt` thiếu, bổ sung em bé (`age=child`, `can_review=true`) bị sót ở `wb13`.
  - `d22_wb14.jpg`: xóa box `person` trùng lặp trên `S3`.
  - `d22_wb15.jpg`, `d22_wb17.jpg`, `d22_wb18.jpg`, `d22_wb20.jpg`: sửa tuổi `child` + `can_review=true` và bổ sung đủ `child_seat` trống/có trẻ bị sót.
  - `d22_wb16.jpg`, `d22_wb19.jpg`: sửa balo đỏ từ `person` sang `item` và điền đủ `belt`.
- Kiểm chéo độc lập `d22_wb08.jpg` (cả OMS và 2 skeleton Pose ở `S3`, `S5`).

## Bằng chứng

- `exports/before/oms.xml`, `exports/after/oms.xml`, `qc/review_log.csv`
- Ảnh đã xử lý: `d22_wb08.jpg`, `d22_wb11.jpg`–`d22_wb20.jpg`
