# Báo cáo nhóm Day 22 OMS

## Seat map và bộ dữ liệu

- **Nhóm:** T050 (Con sói đầu đàn) — Level L2, ca chiều (`class-b`), gồm 4 thành viên tại [TEAM.md](../../TEAM.md).
- **Mã gói đề:** `class-b-student` (`20` ảnh bài làm `d22_wb01.jpg`–`d22_wb20.jpg`, kích thước `960×640`, trong đó `8` ảnh yêu cầu Pose 17 điểm: `w01, w03, w04, w05, w08, w09, w13, w20`).
- **Seat map áp dụng:** `config/seat_maps/zoe_rear.json` (`seat_map_id: zoe_rear_v1`, camera `sviro_zoe_rear` nhìn hàng ghế sau Renault Zoe):
  - `S1`, `S2`: `not_present` (không quan sát thấy trên camera này, không gán).
  - `S3` (ghế trái ảnh), `S4` (ghế giữa), `S5` (ghế phải ảnh): `observable`.
- **Nguồn & giấy phép dữ liệu:** SVIRO / DFKI (`zoe_RGB_wholeImage`), ảnh tổng hợp (`capture_kind: synthetic`), giấy phép **CC BY-NC-SA 4.0** (chi tiết tại [data/licenses/SVIRO.md](../../data/licenses/SVIRO.md)).

## Before/after và ca khó

- **Thống kê lượt trước (`exports/before/`) và sau review (`exports/after/`):**
  - Cả hai bản đều có `20` ảnh OMS (`44` box: `20 person`, `15 child_seat`, `9 item`) và `8` ảnh Pose (`10` skeleton, `10/10` đạt `IN_SCOPE`), **`0` ERROR**, `8` `REVIEW` (`R_PENDING` do bật `can_review=true` trên đủ `8` box trẻ em theo guideline).
  - So sánh `work_noisy.xml` (`w11`–`w20`) với bản nhóm hoàn thiện: đã xử lý triệt để các lỗi mồi gồm `d22_wb11.jpg` (`E_SEAT_LAYOUT` `S1` → `S3` và bổ sung người `S5`), `d22_wb12.jpg` / `d22_wb19.jpg` (`E_SCHEMA` thiếu `belt`, đổi nhầm `person` sang `item`), `d22_wb14.jpg` (`R_DUP_SEAT` xóa box trùng trên `S3`), và bổ sung trẻ em + `child_seat` bị sót ở `wb13`, `wb15`, `wb17`, `wb18`, `wb20`.
- **Đối chiếu lượt gán độc lập lần hai (`src/oms_audit.py iaa`):**
  - Trên 5 ảnh OMS gán độc lập (`d22_wb08`, `d22_wb11`, `d22_wb13`, `d22_wb15`, `d22_wb17`): khớp `14/14` box với `Mean IoU = 0.9758`, không thiếu/thừa box.
  - Trên 3 ảnh Pose gán độc lập (`d22_wb08` 2 người, `d22_wb13` 1 trẻ sơ sinh, `d22_wb20` 1 trẻ em): `4/4` cặp skeleton khớp `state_accuracy = 1.0`, `visible_pck = 1.0`, `occluded_pck = 1.0`.
  - **Ca bất đồng & xử lý (`exports/before` → `exports/after`):** Tại `d22_wb13.jpg` (`b3c031e8f6ed0651-b2`, trẻ sơ sinh nằm ngửa trong nôi ở `S3`), lượt 1 gán `belt=not_fastened` còn lượt 2 (Kim Oanh) gán `belt=unknown`. Reviewer đối chiếu trực tiếp ảnh gốc nhận thấy vùng thân trước bên trong nôi bị tối và che khuất (`occluded=True`), chưa đủ bằng chứng khẳng định tình trạng dây đai → chốt sửa thành `belt=unknown` trong `exports/after/oms.xml` và ghi nhận tại [qc/review_log.csv](../../qc/review_log.csv).
- **Ca tối & Pose đặc biệt:**
  - Thí nghiệm `luma-scan` phát hiện `5` ảnh thiếu sáng nặng (`mean_luma < 20.0`: `d22_wb01.jpg` = `9.97`, `d22_wb03.jpg` = `11.80`, `d22_wb02.jpg` = `15.62`, `d22_wb10.jpg` = `16.09`, `d22_wb18.jpg` = `19.82`). Nhờ kiểm tra ảnh tăng sáng tạm trong `work/bright_preview/` (không thay đổi JPEG gốc), nhóm phát hiện và gán đủ `child_seat` trống màu đen ở `S5` (`d22_wb18.jpg`, `7056a4b8651142f5-b3`) và balo tối ở `S5` (`d22_wb10.jpg`, `7e53676007ce5f70-b2`).
  - Các ảnh Pose ngồi sát mép dưới (`wb01`, `wb03`, `wb08 S5`, `wb09`) có cổ chân (`ID 16, 17`) nằm ngoài khung hình được đánh dấu `outside=1` đúng quy ước; trẻ sơ sinh nằm ngược ở `wb13` (`S3`) có `12` điểm `visible` và `5` điểm vùng đầu `occluded` (`IN_SCOPE`).

## QC và quyết định bàn giao

- Phiếu QC 4 (đủ 8/8 mục `yes` kèm UID bằng chứng): [qc/qc_form.csv](../../qc/qc_form.csv)
- Nhật ký review (12 dòng ghi nhận lỗi prelabel đã sửa, bất đồng IAA và 8 ca `R_PENDING` trẻ em đã xác nhận): [qc/review_log.csv](../../qc/review_log.csv)
- **Quyết định bàn giao:** **Release**
  - Căn cứ: `0` lỗi `ERROR` trên cả `exports/before/` và `exports/after/`; `0` sai sót đối chiếu chéo OMS ↔ Pose (`src/oms_audit.py cross-check`); `8/8` mục QC 4 đạt `yes`; `Mean IoU = 0.9758` giữa hai lượt độc lập; toàn bộ `8` ca trẻ em đều có `can_review=true` và được đối chiếu trực tiếp trên ảnh.

## Phân công và lệnh chạy lại

- Danh sách thành viên và phân công chi tiết xem tại [TEAM.md](../../TEAM.md) và 4 báo cáo cá nhân trong `report/team/`.
- Công cụ bonus (được kiểm thử bằng `src/test_oms_audit.py`, `4 passed`): [src/oms_audit.py](../../src/oms_audit.py) và [src/README.md](../../src/README.md).
- Các lệnh chuẩn hóa, kiểm tra, đối chiếu và xác thực bài nộp từ gốc fork:

```powershell
python -m oms_lab install-pack --pack "../class-b-student"
python -m oms_lab preflight --config config/lab.yaml
python -m pytest -q
python -m oms_lab normalize --input exports/before --manifest work/images.jsonl --out work/before
python -m oms_lab check --input work/before --out reports/before --config config/lab.yaml
python -m oms_lab normalize --input exports/after --manifest work/images.jsonl --out work/after
python -m oms_lab check --input work/after --out reports/after --config config/lab.yaml
python -m oms_lab compare --before reports/before --after reports/after --out reports/compare
python -m pytest src/test_oms_audit.py -q
python src/oms_audit.py luma-scan --manifest work/images.jsonl --images-dir data/images
python src/oms_audit.py cross-check --oms exports/after/oms.xml --pose exports/after/pose.xml
python -m oms_lab strip-metadata
python -m oms_lab verify-submission
```
