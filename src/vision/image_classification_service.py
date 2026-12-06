from PIL import Image, ImageOps

from src.vision.classifier import BreedClassifier
from src.vision.detector import PetDetector


class ImageClassificationService:

    def __init__(
        self,
        detection_threshold=0.70,
        breed_threshold=0.80,
        margin_threshold=0.15
    ):
        self.detector = PetDetector()
        self.classifier = BreedClassifier()

        self.detection_threshold = detection_threshold
        self.breed_threshold = breed_threshold
        self.margin_threshold = margin_threshold

    def predict(self, image: Image.Image):
        image = ImageOps.exif_transpose(image).convert("RGB")

        detections = self.detector.detect(
            image,
            confidence=self.detection_threshold
        )

        if not detections:
            return {
                "status": "no_pet",
                "message": "I couldn't detect a cat or dog in this image.",
                "predictions": []
            }

        if len(detections) > 1:
            return {
                "status": "multiple_pets",
                "message": "Please upload an image containing one pet.",
                "detections": detections,
                "predictions": []
            }

        detection = detections[0]
        species = detection["species"]

        cropped_image = self.detector.crop(
            image,
            detection["bbox"]
        )

        # Retrieve predictions for all supported breeds
        all_predictions = self.classifier.predict(
            cropped_image,
            top_k=len(self.classifier.labels)
        )

        # Preserve the original best prediction for uncertainty checking
        best = all_predictions[0]

        confidence = best["confidence"]

        margin = (
            all_predictions[0]["confidence"]
            - all_predictions[1]["confidence"]
        )

        species_match = best["species"] == species

        # Return only breeds matching the detected species
        predictions = [
            prediction
            for prediction in all_predictions
            if prediction["species"] == species
        ][:3]

        if (
            confidence < self.breed_threshold
            or margin < self.margin_threshold
            or not species_match
        ):
            status = "uncertain"
            message = (
                f"A {species} was detected, but its breed "
                "could not be confidently identified."
            )
        else:
            status = "success"
            message = "Likely breed identified."

        return {
            "status": status,
            "message": message,
            "species": species,
            "detection_confidence": detection["confidence"],
            "bbox": detection["bbox"],
            "predictions": predictions
        }
