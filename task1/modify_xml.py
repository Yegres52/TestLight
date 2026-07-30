#!/usr/bin/env python3

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


XML_FILENAMES = ("annotations.xml", "annotations-2.xml", "annotations-3.xml")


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


def modified_name(path: Path, output_dir: Path) -> Path:
    return output_dir / f"{path.stem}_modified{path.suffix}"


def basename_as_png(name: str) -> str:
    filename = re.split(r"[\\/]", name)[-1]
    return f"{Path(filename).stem}.png"


def indent(element: ET.Element, level: int = 0) -> None:
    spaces = "\n" + level * "  "
    if len(element):
        if not element.text or not element.text.strip():
            element.text = spaces + "  "
        for child in element:
            indent(child, level + 1)
        if not child.tail or not child.tail.strip():
            child.tail = spaces
    if level and (not element.tail or not element.tail.strip()):
        element.tail = spaces


def modify_file(path: Path, output_dir: Path) -> Path:
    tree = ET.parse(path)
    root = tree.getroot()
    images = root.findall("image")
    reversed_ids = [image.attrib.get("id", "") for image in reversed(images)]

    for image, new_id in zip(images, reversed_ids):
        image.set("id", new_id)
        image.set("name", basename_as_png(image.attrib.get("name", "")))

    indent(root)
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = modified_name(path, output_dir)
    tree.write(output_path, encoding="utf-8", xml_declaration=True)
    return output_path


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Reverse image ids and normalize image names in modified XML copies."
    )
    parser.add_argument(
        "--input-dir",
        help="Directory containing annotations.xml, annotations-2.xml, annotations-3.xml.",
    )
    parser.add_argument(
        "--output-dir",
        help="Directory for *_modified.xml files. Defaults to the input directory.",
    )
    args = parser.parse_args()

    input_dir = resolve_input_dir(args.input_dir)
    output_dir = Path(args.output_dir) if args.output_dir else input_dir

    try:
        paths = xml_paths(input_dir)
    except FileNotFoundError as error:
        print(error, file=sys.stderr)
        return 1

    for path in paths:
        output_path = modify_file(path, output_dir)
        print(f"Saved: {output_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
