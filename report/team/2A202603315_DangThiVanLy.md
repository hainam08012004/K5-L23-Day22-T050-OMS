# Báo cáo cá nhân Day 22 OMS

## Phần việc phụ trách

- **Họ tên:** Đặng Thị Vân Ly (`2A202603315`)
- **Vai trò:** Annotator B — Nhóm T050 (Con sói đầu đàn)
- **Phạm vi công việc:**
  - Lượt 1: Gán OMS 5 ảnh trống `d22_wb06.jpg`–`d22_wb10.jpg` và Pose 17 điểm trên 4 ảnh `d22_wb08.jpg`, `d22_wb09.jpg`, `d22_wb13.jpg`, `d22_wb20.jpg`.
  - Lượt 2 (gán độc lập): Gán lại OMS trên `d22_wb15.jpg`, `d22_wb17.jpg`.

## Đóng góp và kiểm chéo

- Gán đầy đủ `child_seat` trống trên `d22_wb06.jpg`, `d22_wb07.jpg`, `d22_wb09.jpg` và gán đủ 3 món `item` trong ảnh tối `d22_wb10.jpg` (túi ở `S3`, balo tối ở `S5`, đồ dưới `floor`).
- Kiểm chéo độc lập `d22_wb15.jpg`, `d22_wb17.jpg`: xác nhận đúng trẻ em ngồi trên `child_seat` (ở `S5` của `wb15` và `S3` của `wb17`), bật `can_review=true`.

## Bằng chứng

- `exports/before/oms.xml`, `exports/before/pose.xml`, `exports/after/oms.xml`, `exports/after/pose.xml`
- Ảnh đối chiếu chính: `d22_wb08.jpg`, `d22_wb09.jpg`, `d22_wb10.jpg`, `d22_wb13.jpg`, `d22_wb15.jpg`, `d22_wb17.jpg`, `d22_wb20.jpg`
