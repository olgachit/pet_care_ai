import time
from PIL import Image, ImageDraw

from src.vision.detector import PetDetector


def main():
    image_path = input("Enter image path: ").strip()
    image = Image.open(image_path).convert("RGB")

    start = time.perf_counter()
    detector = PetDetector()
    load_time = time.perf_counter() - start

    start = time.perf_counter()
    detections = detector.detect(image)
    inference_time = time.perf_counter() - start

    print(f"\nModel loading time: {load_time:.4f}s")
    print(f"Detection time: {inference_time:.4f}s")
    print(f"Pets detected: {len(detections)}")

    if not detections:
        print("No cat or dog detected.")
        return

    result_image = image.copy()
    draw = ImageDraw.Draw(result_image)

    for detection in detections:
        species = detection["species"]
        confidence = detection["confidence"]
        bbox = detection["bbox"]

        print(f"\nSpecies: {species}")
        print(f"Confidence: {confidence:.2%}")
        print(f"Bounding box: {bbox}")

        draw.rectangle(bbox, outline="green", width=4)

        draw.text(
            (bbox[0], max(0, bbox[1] - 15)),
            f"{species}: {confidence:.2%}",
            fill="green"
        )

    result_image.show()


if __name__ == "__main__":
    main()
