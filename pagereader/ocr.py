"""OCR (Optical Character Recognition) for page images.

Acts as an abstraction layer over the underlying OCR model so the
backend can be swapped without changes to any code built on top of it.

Current backend: EasyOCR
Reference: https://github.com/JaidedAI/EasyOCR
"""

# The basic imports
from PIL import Image, ImageOps
import easyocr
import numpy as np


class RegionOCR:
    def __init__(
        self, 
        languages: tuple[str, ...] = ("en",),
        text_labels: tuple[str, ...] = ("title", "plain text", "figure_caption"),
    ):
        """Initialize the OCR model with the desired specifications so it's not called repeatedly in the add_text method.

        Args:
            languages (tuple[str, ...]): The languages to recognize probably "en" for English, "hi" for Hindi
            text_labels (tuple[str, ...]): The region labels that should be processed for OCR (e.g., "title", "plain text", "figure_caption").
        """
        self.languages = languages
        self.text_labels = set(text_labels)
        self.reader = easyocr.Reader(list(languages))
        return

    def add_text(self, detection_result: dict, image_path: str, padding: int = 5) -> None:
        image = ImageOps.exif_transpose(Image.open(image_path))
        image_width = detection_result["image_width"]
        image_height = detection_result["image_height"]
        print(f"OCR opened image dimensions: {image.size}")
        print(f"Detection says: {image_width} x {image_height}")

        for region in detection_result["regions"]:
            if region["label"] in self.text_labels:
                x1, y1, x2, y2 = region["bbox"]
                x1 = max(0, x1 - padding)
                y1 = max(0, y1 - padding)
                x2 = min(image_width, x2 + padding)
                y2 = min(image_height, y2 + padding)
                crop = image.crop((x1, y1, x2, y2))
                region["text"] = self._ocr_crop(crop)
            else:
                region["text"] = None

        # Makes changes to the dictionary in place, so no return value is needed
        return

    def _ocr_crop(self, pil_crop):
        """Run OCR on the cropped image region and return the extracted text.
            Helper function for add_text to keep it clean and modular.
        """
        crop_array = np.array(pil_crop)
        results = self.reader.readtext(crop_array)
        lines = []
        for tuple_from_results in results:
            bbox = tuple_from_results[0]
            text = tuple_from_results[1]
            conf = tuple_from_results[2]
            lines.append(text)

        return " ".join(lines)
    