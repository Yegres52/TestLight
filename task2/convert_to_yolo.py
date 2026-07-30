#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import shutil
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Convert updated COCO annotations to YOLO format.")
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
        "--output-dir",
        type=Path,
        default=Path("yolo_dataset"),
        help="Directory where YOLO dataset will be saved.",
    )
    return parser.parse_args()


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def clamp(value: float) -> float:
    return max(0.0, min(1.0, value))


def yolo_bbox(bbox: list[float], image_width: float, image_height: float) -> tuple[float, float, float, float]:
    x, y, width, height = bbox
    x_center = (x + width / 2) / image_width
    y_center = (y + height / 2) / image_height
    return (
        clamp(x_center),
        clamp(y_center),
        clamp(width / image_width),
        clamp(height / image_height),
    )


def convert(coco: dict[str, Any], dataset_dir: Path, output_dir: Path) -> tuple[int, int]:
    images = {image["id"]: image for image in coco.get("images", [])}
    category_ids = sorted(category["id"] for category in coco.get("categories", []))
    yolo_class_ids = {category_id: index for index, category_id in enumerate(category_ids)}

    annotations_by_image: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for annotation in coco.get("annotations", []):
        annotations_by_image[annotation["image_id"]].append(annotation)

    image_count = 0
    annotation_count = 0

    for image_id, image in images.items():
        source_image = dataset_dir / image["file_name"]
        if not source_image.is_file():
            raise FileNotFoundError(f"Missing image file: {image['file_name']}")

        relative_image_path = Path(image["file_name"])
        destination_image = output_dir / relative_image_path.relative_to("images")
        destination_image.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source_image, destination_image)

        label_path = destination_image.with_suffix(".txt")
        lines: list[str] = []
        for annotation in annotations_by_image.get(image_id, []):
            bbox = annotation.get("bbox")
            if not bbox or len(bbox) != 4:
                continue
            class_id = yolo_class_ids[annotation["category_id"]]
            x_center, y_center, width, height = yolo_bbox(
                [float(value) for value in bbox],
                float(image["width"]),
                float(image["height"]),
            )
            lines.append(
                f"{class_id} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}"
            )
            annotation_count += 1

        label_path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
        image_count += 1

    return image_count, annotation_count


def main() -> int:
    args = parse_args()

    try:
        coco = load_json(args.dataset_dir / args.annotations)
        image_count, annotation_count = convert(coco, args.dataset_dir, args.output_dir)
    except (FileNotFoundError, json.JSONDecodeError, KeyError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"Images converted: {image_count}")
    print(f"YOLO annotations written: {annotation_count}")
    print(f"YOLO dataset: {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
