"""Smoke test for the layout detector.

Usage:
    python -m scripts.run_detect <path-to-image>
"""

import json
import sys

from pagereader.detect import LayoutDetector


def main():
    image_path = sys.argv[1]

    try: 
        detector = LayoutDetector()
    except Exception as e:
        print(f"Error during detection: {e}")
        print("Setting up LayoutDetector failed.")
    
    try:
        result = detector.detect(image_path)
    except Exception as e:
        print(f"Error during detection: {e}")
        print("Detection failed.")

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()