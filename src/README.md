# Mã công cụ bonus — `src/oms_audit.py` (Nhóm T050)

Công cụ hỗ trợ Lead/Reviewer kiểm tra các điểm mà `oms_lab` mặc định để lại kiểm tay theo [RUBRIC.md](../RUBRIC.md):

1. **`luma-scan`**: Đo độ sáng (`mean_luma`, `p05`, `p95`) trên 20 ảnh của ca (`class-b`) để phát hiện các ảnh thiếu sáng có nguy cơ bỏ sót trẻ em/vật thể (`mean_luma < 20.0`), đồng thời xuất bản xem tăng sáng gamma sang `work/` (không làm biến đổi JPEG gốc).
2. **`cross-check`**: Đối chiếu chéo giữa `oms.xml` và `pose.xml` theo cặp `(image_uid, seat)`, kiểm tra đủ 8 ảnh Pose, phát hiện `person` thiếu skeleton, skeleton mồ côi, `UNCERTAIN_SCOPE`, và `person(age=child)` thiếu `child_seat` cùng ghế.
3. **`iaa`**: Đối chiếu hai lượt gán độc lập (Pass 1 vs Pass 2) bằng `match_boxes` và `score_pose`, liệt kê bất đồng về box, thuộc tính (`label`, `seat`, `age`, `belt`, `occluded`, `can_review`) và độ khớp keypoint Pose để đưa vào `qc/review_log.csv`.

## Lệnh chạy lại

```powershell
# 1. Chạy unit test của công cụ bonus
python -m pytest src/test_oms_audit.py -q

# 2. Quét độ sáng 20 ảnh ca chiều (tạo bản xem tăng sáng tạm trong work/bright_preview)
python src/oms_audit.py luma-scan --manifest work/images.jsonl --images-dir data/images --preview-dir work/bright_preview

# 3. Kiểm tra đối chiếu chéo OMS <-> Pose (sau khi có exports/after)
python src/oms_audit.py cross-check --oms exports/after/oms.xml --pose exports/after/pose.xml

# 4. Đối chiếu bản gán lượt 1 vs bản gán độc lập lượt 2
python src/oms_audit.py iaa --pass1-oms exports/before/oms.xml --pass2-oms work/pass2/oms.xml --pass1-pose exports/before/pose.xml --pass2-pose work/pass2/pose.xml
```
