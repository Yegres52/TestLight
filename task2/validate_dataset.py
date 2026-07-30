#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate COCO image paths and references.")
    parser.add_argument(
        "--dataset-dir",
        type=Path,
        default=Path("restructured_dataset"),
        help="Directory with restructured images and annotations.",
    )
    parser.add_argument(
        "--annotations",
        type=Path,
        default=Path("annotations/updated_annotations.json"),
        help="Path to updated annotations relative to --dataset-dir.",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=Path("dataset_report.json"),
        help="Report file path. Relative paths are saved inside --dataset-dir.",
    )
    return parser.parse_args()


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def report_path(dataset_dir: Path, report: Path) -> Path:
    return report if report.is_absolute() else dataset_dir / report


def validate(coco: dict[str, Any], dataset_dir: Path) -> dict[str, Any]:
    images = coco.get("images", [])
    annotations = coco.get("annotations", [])
    categories = coco.get("categories", [])
    image_ids = {image.get("id") for image in images}
    category_ids = {category.get("id") for category in categories}
    annotated_image_ids = {annotation.get("image_id") for annotation in annotations}

    errors: list[str] = []

    for image in images:
        file_name = image.get("file_name", "")
        if not (dataset_dir / file_name).is_file():
            errors.append(f"Missing image file: {file_name}")

    for annotation in annotations:
        image_id = annotation.get("image_id")
        category_id = annotation.get("category_id")
        if image_id not in image_ids:
            errors.append(f"Annotation {annotation.get('id')} references missing image_id={image_id}")
        if category_id not in category_ids:
            errors.append(f"Annotation {annotation.get('id')} references missing category_id={category_id}")

    category_counts = Counter(annotation.get("category_id") for annotation in annotations)
    category_names = {category.get("id"): category.get("name") for category in categories}
    annotations_by_category = {
        category_names.get(category_id, str(category_id)): count
        for category_id, count in sorted(category_counts.items(), key=lambda item: str(item[0]))
    }

    report = {
        "images": len(images),
        "annotations": len(annotations),
        "categories": len(categories),
        "empty_images": len(image_ids - annotated_image_ids),
        "errors_found": len(errors),
        "errors": errors,
        "annotations_by_category": annotations_by_category,
    }
    return report


def main() -> int:
    args = parse_args()
    annotations_path = args.dataset_dir / args.annotations
    output_report = report_path(args.dataset_dir, args.report)

    try:
        coco = load_json(annotations_path)
        report = validate(coco, args.dataset_dir)
    except (FileNotFoundError, json.JSONDecodeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    output_report.parent.mkdir(parents=True, exist_ok=True)
    with output_report.open("w", encoding="utf-8") as file:
        json.dump(report, file, ensure_ascii=False, indent=2)
        file.write("\n")

    print(f"Images: {report['images']}")
    print(f"Annotations: {report['annotations']}")
    print(f"Categories: {report['categories']}")
    print(f"Empty images: {report['empty_images']}")
    print(f"Errors found: {report['errors_found']}")
    print(f"Report: {output_report}")

    return 0 if report["errors_found"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
