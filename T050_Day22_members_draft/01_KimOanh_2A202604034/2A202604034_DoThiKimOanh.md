# Báo cáo cá nhân Day 22 OMS

## Phần việc phụ trách

- **Họ tên:** Đỗ Thị Kim Oanh (`2A202604034`)
- **Vai trò:** Annotator A — Nhóm T050 (Con sói đầu đàn)
- **Phạm vi công việc:**
  - Lượt 1: Gán OMS 5 ảnh trống `d22_wb01.jpg`–`d22_wb05.jpg` và Pose 17 điểm trên 4 ảnh `d22_wb01.jpg`, `d22_wb03.jpg`, `d22_wb04.jpg`, `d22_wb05.jpg`.
  - Lượt 2 (gán độc lập): Gán lại OMS trên `d22_wb11.jpg`, `d22_wb13.jpg` và Pose 17 điểm trên `d22_wb13.jpg`, `d22_wb20.jpg`.

## Đóng góp và kiểm chéo

- Xử lý nhóm ảnh thiếu sáng nặng (`d22_wb01.jpg`, `d22_wb02.jpg`, `d22_wb03.jpg`) dựa theo bản xem tăng sáng và `work/calibration_notes.md`.
- Kiểm chéo độc lập giúp phát hiện/đối chiếu trường hợp em bé trong nôi ở `d22_wb13.jpg` (cùng ghế `S3` có `child_seat`, bật `can_review=true`, thống nhất nhãn `belt` với Lead khi vùng thân dưới tối).

## Bằng chứng

- `exports/before/oms.xml`, `exports/before/pose.xml`, `exports/after/oms.xml`, `exports/after/pose.xml`
- Ảnh đối chiếu chính: `d22_wb01.jpg`, `d22_wb03.jpg`, `d22_wb04.jpg`, `d22_wb05.jpg`, `d22_wb11.jpg`, `d22_wb13.jpg`, `d22_wb20.jpg`
