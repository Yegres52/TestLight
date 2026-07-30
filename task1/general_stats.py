#!/usr/bin/env python3

from __future__ import annotations

import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


XML_FILENAMES = ("annotations.xml", "annotations-2.xml", "annotations-3.xml")
FIGURE_TAGS = {"box", "polygon", "points"}


def resolve_input_dir(input_dir: str | None) -> Path:
    if input_dir:
        return Path(input_dir)

    current_dir = Path.cwd()
    if all((current_dir / name).is_file() for name in XML_FILENAMES):
        return current_dir

    fallback_dir = current_dir.parent / "task_train"
    if all((fallback_dir / name).is_file() for name in XML_FILENAMES):
        return fallback_dir

    return current_dir


def xml_paths(input_dir: Path) -> list[Path]:
    paths = [input_dir / name for name in XML_FILENAMES]
    missing = [str(path) for path in paths if not path.is_file()]
    if missing:
        raise FileNotFoundError("Missing XML files: " + ", ".join(missing))
    return paths


def image_figures(image: ET.Element) -> list[ET.Element]:
    return [child for child in image if child.tag in FIGURE_TAGS]


def image_size(image: ET.Element) -> tuple[int, int]:
    return int(image.attrib["width"]), int(image.attrib["height"])


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Print total image, annotation, figure, and image size statistics."
    )
    parser.add_argument(
        "--input-dir",
        help="Directory containing annotations.xml, annotations-2.xml, annotations-3.xml.",
    )
    args = parser.parse_args()

    try:
        paths = xml_paths(resolve_input_dir(args.input_dir))
    except FileNotFoundError as error:
        print(error, file=sys.stderr)
        return 1

    total_images = 0
    annotated_images = 0
    total_figures = 0
    largest: tuple[int, int, int, str] | None = None
    smallest: tuple[int, int, int, str] | None = None
    largest_count = 0
    smallest_count = 0

    for path in paths:
        root = ET.parse(path).getroot()
        for image in root.findall("image"):
            total_images += 1
            figures = image_figures(image)
            if figures:
                annotated_images += 1
            total_figures += len(figures)

            width, height = image_size(image)
            area = width * height
            name = image.attrib.get("name", "")

            if largest is None or area > largest[0]:
                largest = (area, width, height, name)
                largest_count = 1
            elif area == largest[0]:
                largest_count += 1

            if smallest is None or area < smallest[0]:
                smallest = (area, width, height, name)
                smallest_count = 1
            elif area == smallest[0]:
                smallest_count += 1

    unannotated_images = total_images - annotated_images

    print(f"Total images: {total_images}")
    print(f"Annotated images: {annotated_images}")
    print(f"Unannotated images: {unannotated_images}")
    print(f"Total figures: {total_figures}")

    if largest is not None:
        _, width, height, name = largest
        print(
            f"Largest image: {name} ({width}x{height}), images with this size: {largest_count}"
        )

    if smallest is not None:
        _, width, height, name = smallest
        print(
            f"Smallest image: {name} ({width}x{height}), images with this size: {smallest_count}"
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
