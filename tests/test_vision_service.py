import time
import json
from unittest.mock import Mock

import pytest
from PIL import Image
from src.vision.image_classification_service import ImageClassificationService


@pytest.fixture
def vision_service(monkeypatch):
    detector = Mock()
    classifier = Mock(labels={0: "Pug", 1: "Boxer", 2: "Siamese"})
    monkeypatch.setattr("src.vision.image_classification_service.PetDetector", lambda: detector)
    monkeypatch.setattr("src.vision.image_classification_service.BreedClassifier", lambda: classifier)
    return ImageClassificationService()


def test_no_pet_skips_breed_prediction(vision_service):
    vision_service.detector.detect.return_value = []
    result = vision_service.predict(Image.new("RGB", (20, 20)))

    assert result["status"] == "no_pet"
    assert result["predictions"] == []
    vision_service.detector.crop.assert_not_called()
    vision_service.classifier.predict.assert_not_called()


@pytest.mark.parametrize(("predictions", "status"), [
    ([("Pug", "dog", 0.94), ("Siamese", "cat", 0.04), ("Boxer", "dog", 0.02)], "success"),
    ([("Pug", "dog", 0.55), ("Siamese", "cat", 0.25), ("Boxer", "dog", 0.20)], "uncertain"),
    ([("Siamese", "cat", 0.90), ("Pug", "dog", 0.08), ("Boxer", "dog", 0.02)], "uncertain"),
], ids=["clear-breed", "low-confidence", "species-mismatch"])
def test_breed_prediction_respects_confidence_and_species(vision_service, predictions, status):
    bbox = [1, 2, 16, 18]
    vision_service.detector.detect.return_value = [
        {"species": "dog", "confidence": 0.95, "bbox": bbox}
    ]
    crop = Image.new("RGB", (15, 16))
    vision_service.detector.crop.return_value = crop
    vision_service.classifier.predict.return_value = [
        {"breed": breed, "species": species, "confidence": confidence}
        for breed, species, confidence in predictions
    ]

    result = vision_service.predict(Image.new("RGB", (20, 20)))

    assert result["status"] == status
    assert result["species"] == "dog"
    assert result["bbox"] == bbox
    assert result["detection_confidence"] == 0.95
    assert [item["breed"] for item in result["predictions"]] == ["Pug", "Boxer"]
    assert all(item["species"] == "dog" for item in result["predictions"])
    vision_service.classifier.predict.assert_called_once_with(crop, top_k=3)


def main():
    service = ImageClassificationService()

    while True:
        image_path = input("\nEnter image path (or 'exit'): ").strip()

        if image_path.lower() == "exit":
            break

        try:
            image = Image.open(image_path).convert("RGB")

            start = time.perf_counter()

            result = service.predict(image)

            elapsed = time.perf_counter() - start

            print(json.dumps(result, indent=4))
            print(f"\nTotal inference time: {elapsed:.4f}s")

        except Exception as error:
            print(f"Error: {error}")


if __name__ == "__main__":
    main()
