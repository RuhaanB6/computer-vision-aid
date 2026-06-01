"""Layout region detection for page images.

Acts as an abstraction layer over the underlying detection model so the
backend can be swapped without changes to any code built on top of it.

Current backend: DocLayout-YOLO (DocStructBench weights).
References: https://github.com/opendatalab/DocLayout-YOLO
"""

# The basic imports
from huggingface_hub import hf_hub_download
from doclayout_yolo import YOLOv10
from pathlib import Path



class LayoutDetector:

    def __init__(self, device: str = "cpu", conf: float = 0.2, imgsz: int = 1024):
        """Initialize the layout detector with the desired specifications so it's not called repeatedly in the detect method.

        Args:
            device (str): The device to run the model on (e.g., "cpu", "gpu", "", "cuda").
            conf (float): The minimum confidence for a detection to be considered valid.
            imgsz (int): The size of the input image in pixels.
        """
        self.device = device
        self.conf = conf
        self.imgsz = imgsz

        weights_path = hf_hub_download(
            repo_id="juliozhao/DocLayout-YOLO-DocStructBench",
            filename="doclayout_yolo_docstructbench_imgsz1024.pt",
        )
        self.model = YOLOv10(weights_path)



    def detect(self, image_path: str) -> dict:
        """Detect layout regions (text, titles, figures, tables, etc.) in an image.

        Args:
            image_path (str): The path to the image file.

        Returns:
            dict: A dictionary describing the detection result, with keys:
                - image_path (str): The path to the image file.
                - image_width (int): The width of the image in pixels.
                - image_height (int): The height of the image in pixels.
                - regions (list): A list of dictionaries, each containing:
                    - id (int): Sequential identifier starting at 0, in the order
                    - label (str): The region label (e.g. "text", "title", "list").
                    - confidence (float): Detection confidence between 0 and 1.
                    - bbox (list): Bounding box [x_min, y_min, x_max, y_max] in pixels
        """
        
        # Run the model on the input image and get the raw detection results
        result = self.model.predict(image_path, 
                                    imgsz=self.imgsz, 
                                    conf=self.conf, 
                                    device=self.device)[0]

        # Extracting the relevant information from the raw detection results and formatting it into the output
        regions = []
        for index, box in enumerate(result.boxes):
            regions.append({
                "id": index,
                "label": result.names[int(box.cls)],
                "confidence": float(box.conf),
                "bbox": [int(pixel_coord) for pixel_coord in box.xyxy[0].tolist()]
            })

        result_dict = {
            "image_path": str(image_path),
            "image_width": result.orig_shape[1],
            "image_height": result.orig_shape[0],
            "regions": regions
        }

        # Returning the formatted detection results
        return result_dict
    
    def visualize(self, image_path: str, output_path: str = None) -> None:
        """Visualize the detected layout regions on the input image and save the visualization.

        Args:
            image_path (str): The path to the input image file.
            output_path (str): The path to save the visualized image file.
        """

        # Checking if output path is provided, if not, create a default one by appending "_visualized" to the input image filename
        if output_path is None:
            input_path = Path(image_path)
            PROJECT_ROOT = Path(__file__).resolve().parent.parent
            output_path = PROJECT_ROOT / "outputs" / f"{input_path.stem}_annotated.png"
            output_path.parent.mkdir(parents=True, exist_ok=True)
        
        result = self.model.predict(image_path, 
                                    imgsz=self.imgsz, 
                                    conf=self.conf, 
                                    device=self.device)[0]
        
        result.plot(pil=True, line_width=3, font_size=18).save(output_path)
        return