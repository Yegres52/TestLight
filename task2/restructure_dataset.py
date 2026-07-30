#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import zipfile
from collections import defaultdict
from pathlib import Path
from typing import Any


DEFAULT_ZIP = Path("../task_train/task_train_coco 1.0.zip")
DEFAULT_DATASET_DIR = Path("../task_train/task_train_coco 1.0")
DEFAULT_ANNOTATIONS = Path("annotations/instances_train.json")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Place COCO images into images/<class-or-class_group>/ and update file_name."
    )
    parser.add_argument(
        "--dataset-dir",
        type=Path,
        default=DEFAULT_DATASET_DIR,
        help="Directory with the original COCO dataset.",
    )
    parser.add_argument(
        "--zip-file",
        type=Path,
        default=DEFAULT_ZIP,
        help="COCO archive used if --dataset-dir does not exist.",
    )
    parser.add_argument(
        "--annotations",
        type=Path,
        default=DEFAULT_ANNOTATIONS,
        help="Path to COCO annotations relative to --dataset-dir.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("restructured_dataset"),
        help="Directory where the restructured dataset will be saved.",
    )
    parser.add_argument(
        "--move",
        action="store_true",
        help="Move images instead of copying them. Copying is the default.",
    )
    return parser.parse_args()


def ensure_dataset_dir(dataset_dir: Path, zip_file: Path) -> Path:
    if dataset_dir.is_dir():
        return dataset_dir

    if not zip_file.is_file():
        raise FileNotFoundError(f"Dataset directory and zip file were not found: {dataset_dir}, {zip_file}")

    dataset_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_file) as archive:
        archive.extractall(dataset_dir)
    return dataset_dir


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_json(data: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.write("\n")


def safe_folder_name(name: str) -> str:
    cleaned = re.sub(r"[^0-9A-Za-zА-Яа-я._-]+", "_", name.strip())
    cleaned = re.sub(r"_+", "_", cleaned).strip("._-")
    return cleaned or "unknown"


def find_image(dataset_dir: Path, file_name: str) -> Path:
    relative_path = Path(file_name)
    candidates = [
        dataset_dir / relative_path,
        dataset_dir / "images" / relative_path,
        dataset_dir / "images" / "train" / relative_path.name,
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate

    matches = list((dataset_dir / "images").rglob(relative_path.name))
    if len(matches) == 1:
        return matches[0]

    raise FileNotFoundError(f"Image was not found for file_name={file_name!r}")


def image_category_folders(coco: dict[str, Any]) -> dict[int, str]:
    categories = {
        category["id"]: safe_folder_name(category["name"])
        for category in coco.get("categories", [])
    }

    image_categories: dict[int, set[str]] = defaultdict(set)
    for annotation in coco.get("annotations", []):
        category_name = categories.get(annotation.get("category_id"))
        if category_name:
            image_categories[annotation["image_id"]].add(category_name)

    folders: dict[int, str] = {}
    for image in coco.get("images", []):
        names = sorted(image_categories.get(image["id"], set()))
        folders[image["id"]] = "_".join(names) if names else "empty"
    return folders


def restructure(coco: dict[str, Any], dataset_dir: Path, output_dir: Path, move: bool) -> int:
    folders = image_category_folders(coco)
    images_dir = output_dir / "images"
    copied = 0

    for image in coco.get("images", []):
        source = find_image(dataset_dir, image["file_name"])
        folder = folders[image["id"]]
        destination = images_dir / folder / source.name
        destination.parent.mkdir(parents=True, exist_ok=True)

        if move:
            shutil.move(str(source), destination)
        else:
            shutil.copy2(source, destination)

        image["file_name"] = str(Path("images") / folder / source.name)
        copied += 1

    save_json(coco, output_dir / "annotations" / "updated_annotations.json")
    return copied


def main() -> int:
    args = parse_args()

    try:
        dataset_dir = ensure_dataset_dir(args.dataset_dir, args.zip_file)
        annotations_path = dataset_dir / args.annotations
        coco = load_json(annotations_path)
        image_count = restructure(coco, dataset_dir, args.output_dir, args.move)
    except (FileNotFoundError, json.JSONDecodeError, KeyError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"Images processed: {image_count}")
    print(f"Updated annotations: {args.output_dir / 'annotations' / 'updated_annotations.json'}")
    print(f"Images directory: {args.output_dir / 'images'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
