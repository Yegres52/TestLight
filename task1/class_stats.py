#!/usr/bin/env python3

from __future__ import annotations

import argparse
import sys
import xml.etree.ElementTree as ET
from collections import Counter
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


def main() -> int:
    parser = argparse.ArgumentParser(description="Print figure counts by class label.")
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

    counts: Counter[str] = Counter()
    for path in paths:
        root = ET.parse(path).getroot()
        for image in root.findall("image"):
            for figure in image:
                if figure.tag in FIGURE_TAGS:
                    counts[figure.attrib.get("label", "")] += 1

    for label, count in sorted(counts.items()):
        print(f"{label}: {count}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
