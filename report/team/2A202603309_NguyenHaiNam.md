# Báo cáo cá nhân Day 22 OMS

## Phần việc phụ trách

- **Họ tên:** Nguyễn Hải Nam (`2A202603309`)
- **Vai trò:** Trưởng nhóm (Lead), Reviewer & QC — Nhóm T050 (Con sói đầu đàn)
- **Phạm vi công việc:**
  - Thiết lập fork/repo, cài `.venv`, cài gói ảnh ca chiều (`class-b-student`, 20 ảnh `d22_wb01.jpg`–`d22_wb20.jpg`), chạy `preflight` và kiểm tra trước prelabel `work_noisy.xml`.
  - Hoàn thành Calibration 4 ảnh `d22_c01`–`d22_c04` và phân công job/lượt gán độc lập cho 4 thành viên tại [TEAM.md](../../TEAM.md).
  - Xây dựng công cụ bonus [src/oms_audit.py](../../src/oms_audit.py) + bộ test [src/test_oms_audit.py](../../src/test_oms_audit.py) gồm 3 lệnh (`luma-scan`, `cross-check`, `iaa`).
  - Tổng hợp `exports/before/` từ kết quả 3 thành viên, đối chiếu bản gán độc lập lượt 2, hoàn thiện `exports/after/`, [qc/qc_form.csv](../../qc/qc_form.csv), [qc/review_log.csv](../../qc/review_log.csv), [report/team/group_report.md](group_report.md), chạy `strip-metadata`, `verify-submission` và gắn tag `day22-submission`.

## Đóng góp và kiểm chéo

- Kiểm tra trước `work_noisy.xml` (`w11`–`w20`): phát hiện sẵn 3 `ERROR` (`d22_wb11.jpg` sai ghế `S1`, `d22_wb12.jpg` và `d22_wb19.jpg` thiếu `belt`) và 1 `REVIEW` (`d22_wb14.jpg` `R_DUP_SEAT` trên `S3`) để Thành Đạt xử lý triệt để.
- Chạy thí nghiệm đo độ sáng `luma-scan` trên 20 ảnh `class-b`, phát hiện 5 ảnh thiếu sáng (`d22_wb01.jpg` = `9.97`, `d22_wb03.jpg` = `11.80`, `d22_wb02.jpg` = `15.62`, `d22_wb10.jpg` = `16.09`, `d22_wb18.jpg` = `19.82`), hỗ trợ phát hiện ghế trẻ trống màu đen ở `S5` (`d22_wb18.jpg`: `7056a4b8651142f5-b3`) và balo tối ở `S5` (`d22_wb10.jpg`: `7e53676007ce5f70-b2`).
- Kiểm chéo và phân xử ca bất đồng `d22_wb13.jpg` (`b3c031e8f6ed0651-b2`, giữa lượt 1 và lượt 2 của Kim Oanh): kiểm tra ảnh thực tế thấy vùng thân trước em bé trong nôi bị tối và che khuất nên chốt `belt=unknown` vào `exports/after/oms.xml`, đồng thời xác nhận 8/8 ca `R_PENDING` (`can_review=true` trên trẻ em) và 10/10 skeleton Pose đạt `IN_SCOPE`.

## Bằng chứng

- [TEAM.md](../../TEAM.md), [src/oms_audit.py](../../src/oms_audit.py), [src/test_oms_audit.py](../../src/test_oms_audit.py)
- [qc/pack_manifest.jsonl](../../qc/pack_manifest.jsonl), [qc/qc_form.csv](../../qc/qc_form.csv), [qc/review_log.csv](../../qc/review_log.csv)
- `exports/before/oms.xml`, `exports/before/pose.xml`, `exports/after/oms.xml`, `exports/after/pose.xml`
- Ảnh và UID trọng tâm đã duyệt: `d22_wb10.jpg` (`7e53676007ce5f70-b1..b3`), `d22_wb11.jpg` (`faf3e914a3845084-b1..b2`), `d22_wb13.jpg` (`b3c031e8f6ed0651-b1..b3`), `d22_wb18.jpg` (`7056a4b8651142f5-b1..b3`), `d22_wb20.jpg` (`899305b791615060-b1..b3`).
