"""Bonus QC & independent-review audit tool for Day 22 OMS (Group T050)."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from oms_lab.match import match_boxes
from oms_lab.normalize import load_manifest_by_name, normalize_xml
from oms_lab.pose_score import score_pose
from oms_lab.qc import check_boxes, check_poses, pose_scope
from oms_lab.schema import load_json

COMPARED_ATTRS = ("label", "seat", "age", "belt", "occluded", "can_review")


def _gamma_lut(gamma: float) -> list[int]:
    inv = 1.0 / gamma
    return [min(255, max(0, round(((i / 255.0) ** inv) * 255.0))) for i in range(256)]


def scan_luminance(
    manifest_path: Path,
    images_dir: Path,
    *,
    low_luma_threshold: float = 20.0,
    preview_dir: Path | None = None,
    gamma: float = 2.2,
    only_work: bool = True,
) -> dict:
    """Measure per-image luminance and optionally write non-destructive gamma previews."""
    manifest = load_manifest_by_name(manifest_path)
    lut = _gamma_lut(gamma) if preview_dir is not None else None
    if preview_dir is not None:
        preview_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    for name in sorted(manifest):
        meta = manifest[name]
        if only_work and meta.get("split") != "work":
            continue
        img_path = images_dir / name
        if not img_path.is_file():
            raise FileNotFoundError(f"missing image listed in manifest: {img_path}")
        with Image.open(img_path) as img:
            luma = np.asarray(img.convert("L"))
            mean_luma = float(luma.mean())
            p05 = float(np.percentile(luma, 5))
            p95 = float(np.percentile(luma, 95))
            low_light = mean_luma < low_luma_threshold
            preview_path = None
            if preview_dir is not None and low_light:
                rgb = img.convert("RGB")
                boosted = rgb.point(lut * 3)
                out_file = preview_dir / name
                boosted.save(out_file, quality=95)
                preview_path = str(out_file)
        rows.append({
            "file_name": name,
            "pose_required": bool(meta.get("pose_required")),
            "prelabel": meta.get("prelabel", "none"),
            "mean_luma": round(mean_luma, 2),
            "p05_luma": round(p05, 1),
            "p95_luma": round(p95, 1),
            "low_light": low_light,
            "preview_path": preview_path,
        })

    low_images = [r["file_name"] for r in rows if r["low_light"]]
    return {
        "threshold": low_luma_threshold,
        "total_images": len(rows),
        "low_light_count": len(low_images),
        "low_light_images": low_images,
        "images": rows,
    }


def audit_cross_task(
    oms_xml: Path,
    pose_xml: Path,
    manifest_path: Path,
    seat_map_path: Path,
    thresholds_path: Path,
) -> dict:
    """Audit OMS <-> Pose seat alignment, scope coverage, child_seat pairing, and QC4 counts."""
    manifest = load_manifest_by_name(manifest_path)
    work_manifest = {k: v for k, v in manifest.items() if v.get("split") == "work"} or manifest
    pose_required_names = {k for k, v in work_manifest.items() if v.get("pose_required") is True}

    seat_map = load_json(seat_map_path)
    thresholds = yaml.safe_load(thresholds_path.read_text(encoding="utf-8"))

    oms_payload = normalize_xml(oms_xml, work_manifest)
    pose_payload = normalize_xml(pose_xml, work_manifest)

    images_by_uid = {row["image_uid"]: row for row in oms_payload["images"]}
    box_issues = check_boxes(oms_payload["boxes"], images_by_uid, seat_map, thresholds)
    pose_images_by_uid = {row["image_uid"]: row for row in pose_payload["images"]}
    pose_issues = check_poses(pose_payload["poses"], pose_images_by_uid)

    boxes_by_img = defaultdict(list)
    for box in oms_payload["boxes"]:
        boxes_by_img[box["image_uid"]].append(box)

    poses_by_key = defaultdict(list)
    for skel in pose_payload["poses"]:
        poses_by_key[(skel["image_uid"], skel.get("seat"))].append(skel)

    findings = []
    scope_counts = Counter()

    for img in oms_payload["images"]:
        uid = img["image_uid"]
        fname = img["file_name"]
        img_boxes = boxes_by_img[uid]
        child_seats = {b.get("seat") for b in img_boxes if b["label"] == "child_seat"}
        persons = [b for b in img_boxes if b["label"] == "person"]

        for person in persons:
            if person.get("age") == "child" and person.get("seat") not in child_seats:
                findings.append({
                    "kind": "child_without_child_seat",
                    "file_name": fname,
                    "seat": person.get("seat"),
                    "annotation_uid": person["annotation_uid"],
                })
            if fname in pose_required_names:
                key = (uid, person.get("seat"))
                if not poses_by_key.get(key):
                    findings.append({
                        "kind": "missing_pose_for_person",
                        "file_name": fname,
                        "seat": person.get("seat"),
                        "annotation_uid": person["annotation_uid"],
                    })

    person_keys = {(b["image_uid"], b.get("seat")) for b in oms_payload["boxes"] if b["label"] == "person"}
    for skel in pose_payload["poses"]:
        uid = skel["image_uid"]
        fname = pose_images_by_uid.get(uid, {}).get("file_name", uid)
        scope = pose_scope(skel["points"])
        scope_counts[scope] += 1
        if scope != "IN_SCOPE":
            findings.append({
                "kind": f"pose_{scope.lower()}",
                "file_name": fname,
                "seat": skel.get("seat"),
                "annotation_uid": skel["annotation_uid"],
            })
        if (uid, skel.get("seat")) not in person_keys:
            findings.append({
                "kind": "orphan_pose_without_person",
                "file_name": fname,
                "seat": skel.get("seat"),
                "annotation_uid": skel["annotation_uid"],
            })

    missing_pose_imgs = sorted(pose_required_names - {row["file_name"] for row in pose_payload["images"]})
    for fname in missing_pose_imgs:
        findings.append({"kind": "missing_pose_image", "file_name": fname, "seat": None, "annotation_uid": None})

    label_counts = Counter(b["label"] for b in oms_payload["boxes"])
    issue_counts = Counter(i["rule_id"] for i in [*box_issues, *pose_issues])

    return {
        "oms_images": len(oms_payload["images"]),
        "pose_images": len(pose_payload["images"]),
        "label_counts": dict(label_counts),
        "pose_scope_counts": dict(scope_counts),
        "checker_issue_counts": dict(issue_counts),
        "cross_findings_count": len(findings),
        "cross_findings": findings,
    }


def _diff_box_attrs(box1: dict, box2: dict) -> dict[str, tuple]:
    diffs = {}
    for key in COMPARED_ATTRS:
        v1, v2 = box1.get(key), box2.get(key)
        if v1 != v2:
            diffs[key] = (v1, v2)
    return diffs


def compare_independent_passes(
    pass1_oms: Path,
    pass2_oms: Path,
    manifest_path: Path,
    *,
    pass1_pose: Path | None = None,
    pass2_pose: Path | None = None,
    thresholds_path: Path | None = None,
    min_iou: float = 0.5,
) -> dict:
    """Compare Pass 1 and independent Pass 2 annotations for OMS and optional Pose XMLs."""
    manifest = load_manifest_by_name(manifest_path)
    p1 = normalize_xml(pass1_oms, manifest)
    p2 = normalize_xml(pass2_oms, manifest)

    p2_names = {img["file_name"] for img in p2["images"]}
    uid_to_name = {img["image_uid"]: img["file_name"] for img in p2["images"]}

    p1_boxes_by_uid = defaultdict(list)
    for b in p1["boxes"]:
        if b["image_uid"] in uid_to_name:
            p1_boxes_by_uid[b["image_uid"]].append(b)
    p2_boxes_by_uid = defaultdict(list)
    for b in p2["boxes"]:
        p2_boxes_by_uid[b["image_uid"]].append(b)

    oms_per_image = []
    disagreements = []
    ious = []

    for img in sorted(p2["images"], key=lambda r: r["file_name"]):
        uid = img["image_uid"]
        fname = img["file_name"]
        res = match_boxes(p1_boxes_by_uid[uid], p2_boxes_by_uid[uid], min_iou=min_iou)
        attr_diffs = []
        for pair in res["matches"]:
            ious.append(pair["iou"])
            diffs = _diff_box_attrs(pair["gold"], pair["pred"])
            if diffs:
                attr_diffs.append({
                    "pass1_uid": pair["gold"]["annotation_uid"],
                    "pass2_uid": pair["pred"]["annotation_uid"],
                    "iou": round(pair["iou"], 3),
                    "diffs": diffs,
                })
                disagreements.append({
                    "file_name": fname,
                    "kind": "attribute_mismatch",
                    "detail": ", ".join(f"{k}: {v[0]} vs {v[1]}" for k, v in diffs.items()),
                })
        for b in res["unmatched_gold"]:
            disagreements.append({
                "file_name": fname,
                "kind": "only_in_pass1",
                "detail": f"{b['label']} seat={b.get('seat')} ({b['annotation_uid']})",
            })
        for b in res["unmatched_pred"]:
            disagreements.append({
                "file_name": fname,
                "kind": "only_in_pass2",
                "detail": f"{b['label']} seat={b.get('seat')} ({b['annotation_uid']})",
            })
        oms_per_image.append({
            "file_name": fname,
            "matched": len(res["matches"]),
            "only_in_pass1": len(res["unmatched_gold"]),
            "only_in_pass2": len(res["unmatched_pred"]),
            "attr_disagreements": len(attr_diffs),
        })

    pose_summary = []
    if pass1_pose is not None and pass2_pose is not None:
        if thresholds_path is None:
            thresholds_path = ROOT / "config/thresholds.yaml"
        thresholds = yaml.safe_load(thresholds_path.read_text(encoding="utf-8"))
        pp1 = normalize_xml(pass1_pose, manifest)
        pp2 = normalize_xml(pass2_pose, manifest)
        p2_pose_uids = {img["image_uid"]: img["file_name"] for img in pp2["images"]}
        sk1 = {(s["image_uid"], s.get("seat")): s for s in pp1["poses"] if s["image_uid"] in p2_pose_uids}
        sk2 = {(s["image_uid"], s.get("seat")): s for s in pp2["poses"]}
        for key in sorted(set(sk1) | set(sk2), key=lambda k: (p2_pose_uids.get(k[0], k[0]), k[1] or "")):
            fname = p2_pose_uids.get(key[0], key[0])
            s1, s2 = sk1.get(key), sk2.get(key)
            if s1 is None or s2 is None:
                pose_summary.append({"file_name": fname, "seat": key[1], "status": "missing_in_one_pass"})
                disagreements.append({
                    "file_name": fname,
                    "kind": "pose_missing_in_one_pass",
                    "detail": f"seat={key[1]} ({'only pass2' if s1 is None else 'only pass1'})",
                })
                continue
            metrics = score_pose(s1["points"], s2["points"], thresholds)
            pose_summary.append({"file_name": fname, "seat": key[1], "status": "paired", **metrics})

    return {
        "compared_oms_images": sorted(p2_names),
        "total_matched_boxes": len(ious),
        "mean_matched_iou": None if not ious else round(sum(ious) / len(ious), 4),
        "oms_per_image": oms_per_image,
        "pose_comparison": pose_summary,
        "disagreement_count": len(disagreements),
        "disagreements": disagreements,
    }


def _print_result(command: str, data: dict, as_json: bool) -> None:
    if as_json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return
    if command == "luma-scan":
        print(f"Scanned {data['total_images']} work images (threshold mean_luma < {data['threshold']}):")
        print(f"Low-light images ({data['low_light_count']}): {', '.join(data['low_light_images']) or 'none'}")
        for row in data["images"]:
            flag = " [LOW_LIGHT]" if row["low_light"] else ""
            pose = " [POSE]" if row["pose_required"] else ""
            print(f"  - {row['file_name']}: mean={row['mean_luma']}, p95={row['p95_luma']}{pose}{flag}")
    elif command == "cross-check":
        print(f"OMS images: {data['oms_images']} | Pose images: {data['pose_images']}")
        print(f"Labels: {data['label_counts']} | Pose scopes: {data['pose_scope_counts']}")
        print(f"Checker issues: {data['checker_issue_counts']}")
        print(f"Cross-task findings ({data['cross_findings_count']}):")
        for item in data["cross_findings"]:
            print(f"  - [{item['kind']}] {item['file_name']} seat={item['seat']} ({item['annotation_uid']})")
    else:
        print(f"Compared OMS images: {', '.join(data['compared_oms_images'])}")
        print(f"Matched boxes: {data['total_matched_boxes']} | Mean IoU: {data['mean_matched_iou']}")
        print(f"Disagreements ({data['disagreement_count']}):")
        for item in data["disagreements"]:
            print(f"  - [{item['kind']}] {item['file_name']}: {item['detail']}")
        if data["pose_comparison"]:
            print("Pose comparison:")
            for p in data["pose_comparison"]:
                print(f"  - {p['file_name']} seat={p['seat']}: {p}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Bonus QC & IAA audit tool for Day 22 OMS")
    sub = parser.add_subparsers(dest="command", required=True)

    p_luma = sub.add_parser("luma-scan", help="Detect dark images and optionally generate gamma previews")
    p_luma.add_argument("--manifest", type=Path, default=Path("work/images.jsonl"))
    p_luma.add_argument("--images-dir", type=Path, default=Path("data/images"))
    p_luma.add_argument("--threshold", type=float, default=20.0)
    p_luma.add_argument("--preview-dir", type=Path, default=None)
    p_luma.add_argument("--gamma", type=float, default=2.2)
    p_luma.add_argument("--json", action="store_true")

    p_cross = sub.add_parser("cross-check", help="Check OMS <-> Pose seat coverage and child_seat pairing")
    p_cross.add_argument("--oms", type=Path, required=True)
    p_cross.add_argument("--pose", type=Path, required=True)
    p_cross.add_argument("--manifest", type=Path, default=Path("work/images.jsonl"))
    p_cross.add_argument("--seat-map", type=Path, default=Path("config/seat_maps/zoe_rear.json"))
    p_cross.add_argument("--thresholds", type=Path, default=Path("config/thresholds.yaml"))
    p_cross.add_argument("--json", action="store_true")

    p_iaa = sub.add_parser("iaa", help="Compare Pass 1 vs independent Pass 2 XML exports")
    p_iaa.add_argument("--pass1-oms", type=Path, required=True)
    p_iaa.add_argument("--pass2-oms", type=Path, required=True)
    p_iaa.add_argument("--pass1-pose", type=Path, default=None)
    p_iaa.add_argument("--pass2-pose", type=Path, default=None)
    p_iaa.add_argument("--manifest", type=Path, default=Path("work/images.jsonl"))
    p_iaa.add_argument("--thresholds", type=Path, default=Path("config/thresholds.yaml"))
    p_iaa.add_argument("--min-iou", type=float, default=0.5)
    p_iaa.add_argument("--json", action="store_true")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "luma-scan":
        res = scan_luminance(
            args.manifest,
            args.images_dir,
            low_luma_threshold=args.threshold,
            preview_dir=args.preview_dir,
            gamma=args.gamma,
        )
    elif args.command == "cross-check":
        res = audit_cross_task(args.oms, args.pose, args.manifest, args.seat_map, args.thresholds)
    else:
        res = compare_independent_passes(
            args.pass1_oms,
            args.pass2_oms,
            args.manifest,
            pass1_pose=args.pass1_pose,
            pass2_pose=args.pass2_pose,
            thresholds_path=args.thresholds,
            min_iou=args.min_iou,
        )
    _print_result(args.command, res, args.json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
