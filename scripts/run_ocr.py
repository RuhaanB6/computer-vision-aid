"""Run layout detection + OCR on an image.

Usage:
    python -m scripts.run_ocr <path-to-image>
"""

import json
import sys

from pagereader.detect import LayoutDetector
from pagereader.ocr import RegionOCR


def main():
    image_path = sys.argv[1]

    detector = LayoutDetector()
    ocr = RegionOCR()

    detection = detector.detect(image_path)
    ocr.add_text(detection, image_path)

    print(json.dumps(detection, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()