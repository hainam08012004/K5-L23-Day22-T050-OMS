"""Unit tests for the bonus QC & IAA audit tool in src/oms_audit.py."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from oms_audit import audit_cross_task, compare_independent_passes, main, scan_luminance

ROOT = SRC_DIR.parent


def _write_manifest(path: Path, entries: list[dict]) -> None:
    path.write_text("".join(json.dumps(row) + "\n" for row in entries), encoding="utf-8")


def _skeleton_points(visible_ids: set[int]) -> str:
    lines = []
    for pid in range(1, 18):
        if pid in visible_ids:
            lines.append(f'<points label="{pid}" source="manual" occluded="0" points="{100 + pid * 5:.1f},{100 + pid * 3:.1f}"/>')
        else:
            lines.append(f'<points label="{pid}" source="manual" occluded="0" outside="1" points="0.0,0.0"/>')
    return "\n      ".join(lines)


def test_luma_scan_flags_dark_images_and_writes_previews(tmp_path: Path) -> None:
    images_dir = tmp_path / "images"
    images_dir.mkdir()
    Image.fromarray(np.full((32, 32, 3), 10, dtype=np.uint8)).save(images_dir / "d22_wb01.jpg")
    Image.fromarray(np.full((32, 32, 3), 90, dtype=np.uint8)).save(images_dir / "d22_wb04.jpg")

    manifest_path = tmp_path / "images.jsonl"
    _write_manifest(manifest_path, [
        {"image_uid": "u1", "file_name": "d22_wb01.jpg", "split": "work", "pose_required": True, "prelabel": "none"},
        {"image_uid": "u2", "file_name": "d22_wb04.jpg", "split": "work", "pose_required": False, "prelabel": "none"},
    ])

    preview_dir = tmp_path / "previews"
    result = scan_luminance(manifest_path, images_dir, low_luma_threshold=20.0, preview_dir=preview_dir)
    assert result["total_images"] == 2
    assert result["low_light_images"] == ["d22_wb01.jpg"]
    assert (preview_dir / "d22_wb01.jpg").is_file()
    assert not (preview_dir / "d22_wb04.jpg").exists()


def test_cross_check_detects_missing_pose_orphan_pose_and_child_seat(tmp_path: Path) -> None:
    manifest_path = tmp_path / "images.jsonl"
    _write_manifest(manifest_path, [
        {"image_uid": "u1", "file_name": "d22_wb01.jpg", "width": 960, "height": 640, "split": "work", "pose_required": True},
    ])

    oms_xml = tmp_path / "oms.xml"
    oms_xml.write_text(
        """<?xml version="1.0" encoding="utf-8"?>
<annotations><version>1.1</version>
  <image id="0" name="d22_wb01.jpg" width="960" height="640">
    <box label="person" source="manual" occluded="0" xtl="100" ytl="100" xbr="260" ybr="420">
      <attribute name="seat">S3</attribute>
      <attribute name="age">child</attribute>
      <attribute name="belt">not_fastened</attribute>
      <attribute name="can_review">true</attribute>
    </box>
  </image>
</annotations>
""",
        encoding="utf-8",
    )

    pose_xml = tmp_path / "pose.xml"
    pose_xml.write_text(
        f"""<?xml version="1.0" encoding="utf-8"?>
<annotations><version>1.1</version>
  <image id="0" name="d22_wb01.jpg" width="960" height="640">
    <skeleton label="person" source="manual">
      <attribute name="seat">S5</attribute>
      {_skeleton_points({1, 2, 3, 6, 7})}
    </skeleton>
  </image>
</annotations>
""",
        encoding="utf-8",
    )

    res = audit_cross_task(
        oms_xml,
        pose_xml,
        manifest_path,
        ROOT / "config/seat_maps/zoe_rear.json",
        ROOT / "config/thresholds.yaml",
    )
    kinds = {item["kind"] for item in res["cross_findings"]}
    assert "child_without_child_seat" in kinds
    assert "missing_pose_for_person" in kinds
    assert "orphan_pose_without_person" in kinds
    assert "pose_uncertain_scope" in kinds


def test_iaa_detects_attribute_mismatch_unmatched_box_and_pose_agreement(tmp_path: Path) -> None:
    manifest_path = tmp_path / "images.jsonl"
    _write_manifest(manifest_path, [
        {"image_uid": "u8", "file_name": "d22_wb08.jpg", "width": 960, "height": 640, "split": "work", "pose_required": True},
    ])

    pass1_oms = tmp_path / "p1_oms.xml"
    pass1_oms.write_text(
        """<?xml version="1.0" encoding="utf-8"?>
<annotations><version>1.1</version>
  <image id="0" name="d22_wb08.jpg" width="960" height="640">
    <box label="person" source="manual" occluded="0" xtl="100" ytl="100" xbr="300" ybr="500">
      <attribute name="seat">S3</attribute>
      <attribute name="age">adult</attribute>
      <attribute name="belt">fastened</attribute>
      <attribute name="can_review">false</attribute>
    </box>
  </image>
</annotations>
""",
        encoding="utf-8",
    )

    pass2_oms = tmp_path / "p2_oms.xml"
    pass2_oms.write_text(
        """<?xml version="1.0" encoding="utf-8"?>
<annotations><version>1.1</version>
  <image id="0" name="d22_wb08.jpg" width="960" height="640">
    <box label="person" source="manual" occluded="0" xtl="104" ytl="102" xbr="298" ybr="496">
      <attribute name="seat">S3</attribute>
      <attribute name="age">adult</attribute>
      <attribute name="belt">unknown</attribute>
      <attribute name="can_review">false</attribute>
    </box>
    <box label="item" source="manual" occluded="0" xtl="500" ytl="400" xbr="560" ybr="460">
      <attribute name="seat">S5</attribute>
    </box>
  </image>
</annotations>
""",
        encoding="utf-8",
    )

    pass1_pose = tmp_path / "p1_pose.xml"
    pass2_pose = tmp_path / "p2_pose.xml"
    pose_xml_text = f"""<?xml version="1.0" encoding="utf-8"?>
<annotations><version>1.1</version>
  <image id="0" name="d22_wb08.jpg" width="960" height="640">
    <skeleton label="person" source="manual">
      <attribute name="seat">S3</attribute>
      {_skeleton_points({1, 2, 3, 6, 7, 8})}
    </skeleton>
  </image>
</annotations>
"""
    pass1_pose.write_text(pose_xml_text, encoding="utf-8")
    pass2_pose.write_text(pose_xml_text, encoding="utf-8")

    res = compare_independent_passes(
        pass1_oms,
        pass2_oms,
        manifest_path,
        pass1_pose=pass1_pose,
        pass2_pose=pass2_pose,
        thresholds_path=ROOT / "config/thresholds.yaml",
    )
    assert res["total_matched_boxes"] == 1
    assert res["mean_matched_iou"] > 0.9
    kinds = {d["kind"] for d in res["disagreements"]}
    assert kinds == {"attribute_mismatch", "only_in_pass2"}
    assert res["pose_comparison"][0]["state_accuracy"] == 1.0
    assert res["pose_comparison"][0]["visible_pck"] == 1.0


def test_cli_luma_scan_smoke(tmp_path: Path) -> None:
    images_dir = tmp_path / "images"
    images_dir.mkdir()
    Image.fromarray(np.full((16, 16, 3), 12, dtype=np.uint8)).save(images_dir / "d22_wb01.jpg")
    manifest_path = tmp_path / "images.jsonl"
    _write_manifest(manifest_path, [
        {"image_uid": "u1", "file_name": "d22_wb01.jpg", "split": "work", "pose_required": True, "prelabel": "none"},
    ])
    code = main(["luma-scan", "--manifest", str(manifest_path), "--images-dir", str(images_dir)])
    assert code == 0
