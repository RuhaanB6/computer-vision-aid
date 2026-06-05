"""Interactive page inspector. Click a box to hear it read aloud."""

import subprocess
import sys
import tkinter as tk

from PIL import Image, ImageTk

from pagereader.detect import LayoutDetector
from pagereader.ocr import RegionOCR


def main():
    image_path = sys.argv[1]

    # Run the pipeline
    detector = LayoutDetector()
    ocr = RegionOCR(languages=("en",))
    detection = detector.detect(image_path)
    ocr.add_text(detection, image_path)

    # Load image and scale to fit
    image = Image.open(image_path)
    w, h = image.size
    scale = min(1200 / w, 900 / h, 1.0)
    new_w, new_h = int(w * scale), int(h * scale)
    image = image.resize((new_w, new_h))

    # Build window
    root = tk.Tk()
    root.title("Page Inspector")
    photo = ImageTk.PhotoImage(image)
    canvas = tk.Canvas(root, width=new_w, height=new_h)
    canvas.pack()
    canvas.create_image(0, 0, anchor="nw", image=photo)

    def speak(text):
        if text:
            subprocess.run(["say", text])

    # Draw clickable box around each region with text
    for region in detection["regions"]:
        if not region.get("text"):
            continue
        x1, y1, x2, y2 = region["bbox"]
        x1, y1, x2, y2 = int(x1 * scale), int(y1 * scale), int(x2 * scale), int(y2 * scale)
        rect = canvas.create_rectangle(x1, y1, x2, y2, outline="red", width=2, fill="")
        canvas.tag_bind(rect, "<Button-1>", lambda e, r=region: speak(r["text"]))

    root.mainloop()


if __name__ == "__main__":
    main()