# PetCare AI — Image Classification Progress

## 1. Objective

Implement a computer vision feature that allows users to upload a pet photograph, identify its likely breed and retrieve breed information through the existing `BreedService`.

The vision module remains independent of A2A, MCP, RAG and LLM components.

## 2. Model Training — Completed

| Specification | Result |
|---|---|
| Architecture | ResNet-18 |
| Framework | PyTorch |
| Pretrained weights | ImageNet |
| Dataset | Oxford-IIIT Pet |
| Supported breeds | 37 (25 dogs, 12 cats) |
| Training images | 2,944 |
| Validation images | 736 |
| Test images | 3,669 |
| Feature extraction | 5 epochs |
| Fine-tuning | 3 epochs |
| Total training time | 35.9 minutes |
| Model parameters | Approximately 11.2M |
| Model size | Approximately 45 MB |
| Best validation accuracy | 91.98% |
| Top-1 test accuracy | 89.67% |
| Top-3 test accuracy | 97.96% |

Training was performed using Google Colab with a T4 GPU. The final model supports local CPU inference.

## 3. Folder Structure

```text
Pet_Care_AI/
├── resources/
│   └── vision/
│       ├── petcare_resnet18.pth
│       ├── breed_labels.csv
│       ├── preprocessing.json
│       └── model_metrics.json
├── src/
│   └── vision/
│       ├── __init__.py
│       ├── classifier.py
│       ├── detector.py
│       └── service.py
├── tests/
│   └── test_vision.py
└── requirements.txt
```

## 4. Component Responsibilities

| Component | Responsibility |
|---|---|
| `classifier.py` | ResNet-18 inference and breed prediction |
| `detector.py` | YOLO cat/dog detection and optional cropping |
| `service.py` | Coordinate detection, classification and uncertainty handling |
| `test_vision.py` | Independent vision module testing |

## 5. Proposed Pipeline

```mermaid
flowchart TD
    A[Image Upload] --> B[YOLO Detection]
    B --> C{Cat or Dog Detected?}
    C -->|No| D[Reject Image]
    C -->|Yes| E[ResNet-18 Classification]
    E --> F{Sufficient Confidence?}
    F -->|No| G[Uncertain Breed]
    F -->|Yes| H[Top-3 Predictions]
    H --> I[User Confirmation]
    I --> J[Existing BreedService]
```

## 6. Dependencies

- torch
- torchvision
- ultralytics
- pillow

Use `python3` for terminal commands.

## 7. Implementation Checklist

- [x] Download and prepare dataset
- [x] Train classification head
- [x] Fine-tune ResNet-18
- [x] Evaluate official test dataset
- [x] Test external images
- [x] Export model artifacts
- [x] Create project folder structure
- [x] Install vision dependencies
- [x] Create Git branch `image-classification`
- [ ] Implement `classifier.py`
- [ ] Verify CPU inference and benchmark speed
- [ ] Inspect trained `.pth` parameters
- [ ] Implement YOLO detection
- [ ] Implement `service.py`
- [ ] Implement uncertainty filtering
- [ ] Test complete vision pipeline
- [ ] Integrate with Streamlit
- [ ] Connect existing BreedService
- [ ] Final application testing

## 8. Known Limitations

- Only 37 breeds are supported.
- Unsupported breeds may be incorrectly classified.
- Softmax confidence does not guarantee correctness.
- YOLO detection and confidence filtering require practical testing.
- CPU inference performance has not yet been benchmarked.
- The updated application architecture must be inspected before final integration.

## 9. Current Task

Implement `src/vision/classifier.py` using the exported ResNet-18 weights, breed labels and preprocessing configuration.

Test the classifier independently before implementing YOLO or integrating it into the existing application.

No additional model training is currently required.
