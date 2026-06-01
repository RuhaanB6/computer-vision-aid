"""Smoke test for the layout detector visualizer.

Usage:
    python -m scripts.run_visualize <path-to-image>
"""

import sys

from pagereader.detect import LayoutDetector


def main():
    image_path = sys.argv[1]

    try: 
        detector = LayoutDetector()
    except Exception as e:
        print(f"Error during detection: {e}")
        print("Setting up LayoutDetector failed.")
        sys.exit(1)
    
    try:
        detector.visualize(image_path)
    except Exception as e:
        print(f"Error during visualization: {e}")
        print("Visualization failed.")
        sys.exit(1)


if __name__ == "__main__":
    main()