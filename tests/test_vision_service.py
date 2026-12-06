import time
import json

from PIL import Image
from src.vision.image_classification_service import ImageClassificationService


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
