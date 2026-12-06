import time
from pathlib import Path

from PIL import Image

from src.vision.classifier import BreedClassifier


def main():
    image_path = input("Enter image path: ").strip()
    image = Image.open(Path(image_path)).convert("RGB")

    start = time.perf_counter()
    classifier = BreedClassifier()
    load_time = time.perf_counter() - start

    print(f"\nModel loading time: {load_time:.4f}s")

    start = time.perf_counter()
    predictions = classifier.predict(image)
    inference_time = time.perf_counter() - start

    print("\nTop-3 predictions:")

    for idx, prediction in enumerate(predictions, start=1):
        print(
            f"{idx}. {prediction['breed']} | "
            f"{prediction['species']} | "
            f"{prediction['confidence']:.2%}"
        )

    print(f"\nInference time: {inference_time:.4f}s")

    # Verify repeated predictions
    repeated_predictions = classifier.predict(image)

    print(
        "Deterministic output:",
        predictions == repeated_predictions
    )

    # Benchmark repeated inference
    runs = 10

    start = time.perf_counter()

    for _ in range(runs):
        classifier.predict(image)

    average_time = (time.perf_counter() - start) / runs

    print(f"Average inference time: {average_time:.4f}s")


if __name__ == "__main__":
    main()
