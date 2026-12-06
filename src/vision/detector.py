from pathlib import Path

from PIL import Image
from ultralytics import YOLO


class PetDetector:

    def __init__(self):
        self.resource_dir = (
            Path(__file__).resolve().parents[2]
            / "resources" / "vision"
        )

        self.model = YOLO(
            str(self.resource_dir / "yolo11n.pt")
        )

    def detect(self, image: Image.Image, confidence: float = 0.5):
        image = image.convert("RGB")

        results = self.model.predict(
            source=image,
            device="cpu",
            conf=confidence,
            verbose=False
        )

        detections = []

        for result in results:
            for box in result.boxes:
                class_id = int(box.cls.item())
                species = result.names[class_id]

                if species not in ("cat", "dog"):
                    continue

                detections.append({
                    "species": species,
                    "confidence": box.conf.item(),
                    "bbox": box.xyxy[0].int().tolist()
                })

        detections.sort(
            key=lambda item: item["confidence"],
            reverse=True
        )

        return detections

    def crop(self, image: Image.Image, bbox: list):
        return image.crop(tuple(bbox))
