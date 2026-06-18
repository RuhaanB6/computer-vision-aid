"""Interactive page inspector. Click a box to hear it read aloud."""

import subprocess
import sys
import tkinter as tk
import platform

from PIL import Image, ImageOps, ImageTk

from pagereader.detect import LayoutDetector
from pagereader.ocr import RegionOCR


class PageInspector:
    def __init__(self, image_path, detection):
        self.detection = detection
        self.current_speech = None

        # Load and scale image — exif_transpose corrects EXIF rotation before any size math
        image = ImageOps.exif_transpose(Image.open(image_path))
        w, h = image.size
        self.scale = min(1200 / w, 900 / h, 1.0)
        new_w, new_h = int(w * self.scale), int(h * self.scale)
        image = image.resize((new_w, new_h))

        # Window
        self.root = tk.Tk()
        self.root.title("Page Inspector")
        self.photo = ImageTk.PhotoImage(image)
        self.canvas = tk.Canvas(self.root, width=new_w, height=new_h)
        self.canvas.pack()
        self.canvas.create_image(0, 0, anchor="nw", image=self.photo)

        # Escape stops speech
        self.root.bind("<Escape>", lambda e: self.stop_speech())

        # Build a list of clickable regions: (scaled_bbox, region)
        self.regions_with_boxes = []
        for region in detection["regions"]:
            if not region.get("text"):
                continue
            x1, y1, x2, y2 = region["bbox"]
            x1 = int(x1 * self.scale)
            y1 = int(y1 * self.scale)
            x2 = int(x2 * self.scale)
            y2 = int(y2 * self.scale)
            # Outline only — no fill, no stipple
            self.canvas.create_rectangle(x1, y1, x2, y2, outline="red", width=2)
            self.regions_with_boxes.append(((x1, y1, x2, y2), region))

        # Single canvas-level click handler does the hit-testing
        self.canvas.bind("<Button-1>", self.on_canvas_click)

        # Clean up on close to stop any in-progress speech
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def stop_speech(self):
        """Kill any in-progress speech."""
        if self.current_speech and self.current_speech.poll() is None:
            self.current_speech.terminate()
            self.current_speech = None

    def speak(self, text):
        """Stop any current speech, then start new speech (non-blocking)."""
        if not text:
            return
        self.stop_speech()
        self.current_speech = subprocess.Popen(self._tts_command(text))
        print(f"Speaking: {text}")

    def run(self):
        self.root.mainloop()
    
    def on_canvas_click(self, event):
        """Find which region (if any) contains the click and speak it."""
        x, y = event.x, event.y
        for (x1, y1, x2, y2), region in self.regions_with_boxes:
            if x1 <= x <= x2 and y1 <= y <= y2:
                self.speak(region["text"])
                return
    
    def on_close(self):
        """Stop any speech and close the window."""
        self.stop_speech()
        self.root.destroy()

    def _tts_command(self, text):
        """Return the OS-appropriate command to speak `text` aloud."""
        system = platform.system()
        if system == "Darwin":  # macOS
            return ["say", text]
        elif system == "Linux":
            return ["espeak", text]
        elif system == "Windows":
            return [
                "powershell", "-Command",
                f"Add-Type -AssemblyName System.Speech; "
                f"(New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak('{text}')",
            ]
        else:
            raise RuntimeError(f"No TTS configured for platform: {system}")


def main():
    image_path = sys.argv[1]
    detector = LayoutDetector()
    ocr = RegionOCR(languages=("en",))
    detection = detector.detect(image_path)
    ocr.add_text(detection, image_path)

    inspector = PageInspector(image_path, detection)
    inspector.run()


if __name__ == "__main__":
    main()