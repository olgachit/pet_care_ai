import csv
import json
from pathlib import Path

import torch
from torch import nn
from torchvision import models, transforms
from PIL import Image


class BreedClassifier:

    def __init__(self):
        self.device = torch.device("cpu")

        self.resource_dir = (
            Path(__file__).resolve().parents[2]
            / "resources" / "vision"
        )

        self.config = self._load_config()
        self.labels = self._load_labels()
        self.transform = self._build_transform()
        self.model = self._load_model()

    def _load_config(self):
        with open(self.resource_dir / "preprocessing.json") as f:
            return json.load(f)

    def _load_labels(self):
        with open(self.resource_dir / "breed_labels.csv") as f:
            return {
                int(row["class_id"]): row
                for row in csv.DictReader(f)
            }

    def _build_transform(self):
        return transforms.Compose([
            transforms.Resize(self.config["resize"]),
            transforms.CenterCrop(self.config["center_crop"]),
            transforms.ToTensor(),
            transforms.Normalize(
                self.config["mean"],
                self.config["std"]
            )
        ])

    def _load_model(self):
        model = models.resnet18(weights=None)

        model.fc = nn.Linear(
            model.fc.in_features,
            self.config["num_classes"]
        )

        state_dict = torch.load(
            self.resource_dir / "petcare_resnet18.pth",
            map_location=self.device,
            weights_only=True
        )

        model.load_state_dict(state_dict)
        model.to(self.device)
        model.eval()

        return model

    def predict(self, image: Image.Image, top_k: int = 3):
        image = image.convert("RGB")

        input_tensor = self.transform(image)
        input_tensor = input_tensor.unsqueeze(0).to(self.device)

        with torch.inference_mode():
            outputs = self.model(input_tensor)
            probabilities = torch.softmax(outputs, dim=1)
            scores, indices = probabilities.topk(top_k, dim=1)

        predictions = []

        for score, idx in zip(scores[0], indices[0]):
            class_id = idx.item()
            label = self.labels[class_id]

            predictions.append({
                "class_id": class_id,
                "breed": label["breed"],
                "species": label["species"],
                "confidence": score.item()
            })

        return predictions
