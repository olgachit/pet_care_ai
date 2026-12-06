# PetCare AI — Computer Vision

## 1. Overview

The computer vision feature enables users to upload a pet photograph directly in the AI Assistant and ask questions about its breed, characteristics, or care requirements.

The system combines two deep learning models:

- **YOLO11n** — detects cats and dogs and extracts the relevant region from the image.
- **ResNet-18** — a custom fine-tuned model that classifies the detected pet into one of 37 supported breeds.

Both models run locally on the CPU. The resulting image observation is passed to the selected AI Assistant, allowing it to combine visual recognition with its existing knowledge, retrieval capabilities, and specialist tools.

## 2. Model Training and Evaluation

### 2.1 Dataset

The breed classification model was trained using the [Oxford-IIIT Pet Dataset](https://www.robots.ox.ac.uk/~vgg/data/pets/), which contains images of 37 pet breeds, including 25 dog breeds and 12 cat breeds.

| Dataset | Images | Distribution |
|---|---:|---:|
| Training | 2,944 | 40.1% |
| Validation | 736 | 10.0% |
| Testing | 3,669 | 49.9% |
| **Total** | **7,349** | **100%** |

Unlike conventional dataset splits, this project follows the official Oxford-IIIT Pet Dataset partition, which provides 3,680 training and validation images and 3,669 test images.

The official training set was further divided using an 80/20 stratified split to preserve breed distribution. The official test set remained untouched throughout training and model selection.

Although this results in fewer training images than testing images, preserving the official test set ensures consistent benchmark evaluation and enables comparison with other models evaluated on the same dataset.

Transfer learning from ImageNet-pretrained ResNet-18 reduces the need for large amounts of task-specific training data, allowing the model to adapt existing visual features to pet breed classification.


### 2.2 Transfer Learning

ResNet-18, pretrained on ImageNet, was selected as the classification architecture because of its balance between predictive performance, model size, and CPU inference efficiency.

Training was conducted in two stages:

**Stage 1 — Feature Extraction**

- Freeze the pretrained backbone.
- Replace the final classification layer with a 37-class output layer.
- Train the classification head for 5 epochs.

**Stage 2 — Fine-Tuning**

- Unfreeze the final residual block and classification head.
- Fine-tune the selected layers for 3 additional epochs using smaller learning rates.
- Select the best checkpoint based on validation accuracy.

Training was performed using PyTorch on an NVIDIA T4 GPU.

### 2.3 Training Results

| Metric | Result |
|---|---:|
| Feature extraction validation accuracy | 91.03% |
| Best validation accuracy after fine-tuning | **91.98%** |
| Test Top-1 accuracy | **89.67%** |
| Test Top-3 accuracy | **97.96%** |
| Test loss | 0.3910 |
| Total training time | 35.9 minutes |
| Model parameters | ~11.2 million |
| Model size | ~45 MB |

The selected checkpoint was obtained during the second fine-tuning epoch.

These results represent the performance of the ResNet-18 classifier on the held-out test dataset, not the accuracy of the complete detection and classification pipeline.

### 2.4 Model Artifacts

The trained model and supporting configuration files are stored in `resources/vision/`.

| Artifact | Description |
|---|---|
| [petcare_resnet18.pth](../resources/vision/petcare_resnet18.pth) | Fine-tuned breed classification model |
| [yolo11n.pt](../resources/vision/yolo11n.pt) | Pretrained YOLO object detection model |
| [breed_labels.csv](../resources/vision/breed_labels.csv) | Supported breed labels and species |
| [preprocessing.json](../resources/vision/preprocessing.json) | Image preprocessing configuration |
| [model_metrics.json](../resources/vision/model_metrics.json) | Training and evaluation metrics |

## 3. System Architecture

### 3.1 High-Level Architecture

The computer vision module operates independently of the AI Assistant's language models and agent orchestration. Image processing and breed recognition are performed locally before the resulting observation is passed to the selected assistant.

```mermaid
flowchart LR
    A["User<br/>Photo + Question"] --> B["AI Assistant"]

    subgraph CV["Local Computer Vision"]
        direction LR
        C["YOLO11n<br/>Pet Detection"] --> D["ResNet-18<br/>Breed Classification"]
        D --> E["Result Validation"]
    end

    B --> C
    E --> F["Image Observation"]
    F --> G["AI Assistant Engine"]
    B -->|Original Question| G

    G --> H["Direct AI"]
    G --> I["Deep Agents Concierge"]

    H --> J["Assistant Response"]
    I --> J
```

The original question remains available to the assistant, while the computer vision module provides additional factual context about the uploaded image.

No image bytes are transmitted to hosted language models.

### 3.2 YOLO — Pet Detection

YOLO11n acts as the first stage of the vision pipeline. It uses pretrained COCO weights without additional training.

Its responsibilities are to:

- Detect cats and dogs in the uploaded image.
- Determine whether the image contains zero, one, or multiple supported pets.
- Extract the bounding box of a detected pet.
- Crop the relevant region before breed classification.

Using object detection before classification reduces the influence of unrelated background objects and prevents every uploaded image from being directly treated as a supported pet breed.

### 3.3 ResNet-18 — Breed Classification

When exactly one supported pet is detected, the extracted region is passed to the fine-tuned ResNet-18 classifier.

The image is converted to RGB, resized, center-cropped to 224 × 224 pixels, and normalized using the model's preprocessing configuration.

The classifier produces scores across all 37 supported breeds. The vision service then evaluates the highest-scoring prediction, its margin over the second prediction, and its species agreement with YOLO.

### 3.4 Detailed Inference Pipeline

```mermaid
flowchart TD
    A["Uploaded Image"] --> B["Validate Image and Correct Orientation"]
    B --> C["YOLO11n Object Detection"]

    C --> D["Filter Cat and Dog Detections"]
    D --> E{"Number of Detected Pets"}

    E -->|Zero| F["no_pet"]
    E -->|Multiple| G["multiple_pets"]
    E -->|One| H["Extract Pet Bounding Box"]

    H --> I["Crop Detected Pet"]
    I --> J["Image Preprocessing"]
    J --> K["Fine-Tuned ResNet-18"]
    K --> L["Rank 37 Breed Predictions"]

    L --> M{"Prediction Validation"}

    M -->|Passed| N["success"]
    M -->|Failed| O["uncertain"]

    F --> P["Structured Vision Result"]
    G --> P
    N --> P
    O --> P

    P --> Q["Format Image Observation"]
    Q --> R["AI Assistant"]
```

The validation stage uses the following configurable thresholds:

| Validation criterion | Default |
|---|---:|
| YOLO detection confidence | 0.70 |
| Minimum breed prediction score | 0.80 |
| Minimum margin over second prediction | 0.15 |
| Species agreement between both models | Required |

The prediction margin helps reject ambiguous classifications where two breeds receive similar scores. Species agreement prevents a dog detection from being accepted as a cat breed, or vice versa.

These thresholds were selected through practical smoke testing and have not yet been calibrated on an independent real-world dataset.

### 3.5 Vision Backend Output Schema

The `ImageClassificationService` returns a structured Python dictionary representing the outcome of the vision pipeline. The result can be serialized into JSON and consumed independently of the underlying computer vision models.

The output schema varies depending on the inference status.

#### Scenario 1 — Successful or Uncertain Classification

When exactly one cat or dog is detected, the backend returns the detected species, bounding box, detection confidence, and up to three ranked breed predictions.

Both `success` and `uncertain` use the same output schema.

```json
{
  "status": "success",
  "message": "Breed identified successfully.",
  "species": "dog",
  "detection_confidence": 0.96,
  "bbox": [42, 35, 510, 480],
  "predictions": [
    {
      "class_id": 25,
      "breed": "Pug",
      "species": "dog",
      "confidence": 0.931
    },
    {
      "class_id": 20,
      "breed": "Japanese Chin",
      "species": "dog",
      "confidence": 0.032
    },
    {
      "class_id": 10,
      "breed": "Chihuahua",
      "species": "dog",
      "confidence": 0.015
    }
  ]
}
```

The `status` is determined by the prediction score, prediction margin, and species agreement:

- `success`: The highest-ranked breed prediction satisfies all validation requirements.
- `uncertain`: A pet was detected, but its breed prediction does not satisfy one or more validation requirements.

An uncertain result may still contain ranked breed candidates, but they must not be interpreted as reliable breed identification.

#### Scenario 2 — No Supported Pet Detected

When no cat or dog is confidently detected, the classification stage is skipped.

```json
{
  "status": "no_pet",
  "message": "No cat or dog was confidently detected."
}
```

This status may occur when an image contains unrelated objects, unsupported animals, or a pet that the detector could not confidently recognize.

#### Scenario 3 — Multiple Pets Detected

When multiple cats or dogs are detected, breed classification is skipped, and the detected pets are returned.

```json
{
  "status": "multiple_pets",
  "message": "Multiple pets were detected.",
  "detections": [
    {
      "species": "dog",
      "confidence": 0.94,
      "bbox": [20, 45, 250, 380]
    },
    {
      "species": "cat",
      "confidence": 0.91,
      "bbox": [280, 60, 490, 390]
    }
  ]
}
```

The user is encouraged to submit a separate photograph of each pet.

#### Response Fields

| Field | Description |
|---|---|
| `status` | Final outcome of the vision pipeline |
| `message` | Human-readable description of the outcome |
| `species` | Detected animal species |
| `detection_confidence` | YOLO detection score |
| `bbox` | Bounding box coordinates in `[x1, y1, x2, y2]` format |
| `predictions` | Ranked breed classification candidates |
| `class_id` | Breed class identifier |
| `breed` | Predicted breed name |
| `confidence` | Detection or classification score, depending on context |
| `detections` | List of detected pets in a multiple-pet image |

#### Image Analysis Failure

Invalid uploads and inference exceptions are handled separately at the application level. They are not additional classification statuses.

If image analysis fails, the user receives a warning, and the original text question can still be processed by the AI Assistant.

#### Integration with the AI Assistant

The structured backend result is converted into a concise textual observation before being passed to the selected assistant.

For example:

```text
Detected species: dog. Likely breed: Pug.
```

The structured result retains bounding boxes, prediction scores, and class identifiers for internal use and potential future integrations.

#### Sample Inference Results

- [Successful classification](../sample_data/vision/success.json)
- [Uncertain classification](../sample_data/vision/uncertain.json)
- [No supported pet detected](../sample_data/vision/no_pet.json)
- [Multiple pets detected](../sample_data/vision/multiple_pets.json)

## 4. AI Assistant Integration

The vision feature is integrated directly into the existing Streamlit chat interface. Users can attach a photograph alongside a text question without navigating to a separate classification page.

Examples of supported questions include:

- What breed is this dog?
- What are the characteristics of this cat?
- How should I take care of this pet?
- What health problems are common for this breed?

### 4.1 Vision Context

The computer vision module returns a structured result with one of four possible statuses:

| Status | Description |
|---|---|
| `success` | A likely breed satisfies the validation requirements. |
| `uncertain` | A pet is detected, but its breed cannot be reliably identified. |
| `no_pet` | No cat or dog is confidently detected. |
| `multiple_pets` | More than one supported pet is detected. |

This result is converted into a concise textual observation. Shared conditional vision instructions guide the assistant to communicate predictions naturally, acknowledge uncertainty, and avoid unsupported visual claims.

Confidence scores remain available internally but are omitted from the default textual observation.

### 4.2 Supported Assistant Engines

The same computer vision pipeline supports both existing assistant architectures.

```mermaid
flowchart LR
    A["Structured Vision Result"] --> B["Shared Observation Formatter"]
    C["Shared Vision Instructions"] --> D["Request Context"]
    B --> D
    E["Original User Question"] --> D

    D --> F["Direct AI"]
    D --> G["Deep Agents Concierge"]

    F --> H["Groq Qwen"]
    F --> I["Local Qwen"]

    G --> J["Existing Specialist Agents and Tools"]
```

**Direct AI** receives the image observation alongside the original question, with vision-specific instructions included in its per-request system message.

**Deep Agents Concierge** receives the original question and labeled image observation together, supported by the same shared vision instructions. Concierge can then use its existing specialist agents and tools to provide additional information.

Vision processing does not depend on A2A, MCP, RAG, or any language model. Existing text-only requests, welfare checks, and conversation persistence retain their original behavior.

## 5. Supported Capabilities and Limitations

### Supported Animals and Breeds

The object detection stage supports cats and dogs. The classification stage recognizes a fixed set of 37 breeds from the Oxford-IIIT Pet Dataset:

- 25 dog breeds.
- 12 cat breeds.

The complete list is available in [breed_labels.csv](../resources/vision/breed_labels.csv).

The detector can recognize a cat or dog even when its breed is not included in the classification dataset. However, the classifier cannot reliably identify breeds outside its supported classes.

### Image Requirements

The system accepts JPG, JPEG, and PNG images containing a single pet. Images must not exceed 10 MB, 6,000 pixels per side, or 20 megapixels.

Users should provide a clear photograph in which the pet is reasonably visible. Images containing multiple pets require separate uploads for individual breed identification.

Photographs containing other animals, unrelated objects, or no confidently detected cat or dog are not eligible for breed classification.

### Classification Limitations

The breed classifier is a closed-set classification model. Its predictions are restricted to the 37 classes on which it was trained.

Unsupported breeds and mixed-breed pets may resemble supported breeds and receive plausible but incorrect predictions. Confidence thresholds and species validation reduce this risk but cannot eliminate it completely.

A prediction should therefore be interpreted as a likely visual match rather than a confirmed breed identity. The system does not determine genetic heritage, diagnose medical conditions, or perform general-purpose image understanding.

### Image Privacy and Storage

All image inference is performed locally by the PetCare AI application. Hosted language models receive only the generated textual observation.

Uploaded images and structured vision results are maintained in Streamlit session state rather than permanently stored in SQLite. Reopened conversations restore text messages but not previously uploaded photographs.

## 6. Implementation Structure

```text
src/
├── vision/
│   ├── __init__.py
│   ├── detector.py
│   ├── classifier.py
│   └── service.py
└── agents/
    └── request_context.py

app/
└── components/
    └── chat_component.py

resources/
└── vision/
    ├── petcare_resnet18.pth
    ├── yolo11n.pt
    ├── breed_labels.csv
    ├── preprocessing.json
    └── model_metrics.json

tests/
├── test_vision.py
├── test_detector.py
└── test_vision_service.py
```

The vision module separates object detection, breed classification, and inference coordination into independent components. The chat component handles image attachments and passes the resulting observation to the selected assistant.

Both models are lazily loaded and cached using `st.cache_resource`. A synchronization lock protects shared model access, and each valid attachment is analyzed only once per submitted turn.

## 7. Testing and Performance

### 7.1 Local Vision Testing

The combined detection and classification pipeline was smoke-tested using supported breeds, unsupported breeds, non-pet images, and photographs containing multiple pets.

| Test scenario | Expected result | Result |
|---|---|---|
| Supported Pug | `success` | Passed |
| Supported Siamese cat | `success` | Passed |
| Unsupported dog breed | `uncertain` | Passed |
| Person holding a pet | `uncertain` | Passed |
| Car photograph | `no_pet` | Passed |
| Unsupported animal | `no_pet` | Passed |
| Multiple pets | `multiple_pets` | Passed |

These selected cases verify functional behavior but do not constitute a statistical evaluation of the complete pipeline.

### 7.2 AI Assistant Integration Testing

| Scenario | Groq Direct AI | Concierge |
|---|---|---|
| Supported breed identification | Passed | Passed |
| Unsupported breed handling | Passed | Passed after refinement |
| Non-pet image handling | Passed | Passed after refinement |
| Multiple-pet handling | Passed | Passed |
| Breed-specific care question | Passed | Passed |

Additional automated and mocked checks verified image validation, message construction, conditional vision instructions, profile independence, welfare blocking, text persistence, and avoidance of repeated inference.

Live Local Qwen integration remains unverified. A separate text-only breed lookup issue and an existing system-prompt length test failure were observed outside the computer vision scope.

### 7.3 CPU Inference Performance

Local performance was measured on a MacBook Pro with an Apple M3 Pro processor.

| Operation | Measured time |
|---|---:|
| ResNet-18 model loading | 169.7 ms |
| Average ResNet-18 inference | 14.9 ms |
| YOLO model loading | 67.5 ms |
| First YOLO detection | 758.8 ms |
| Combined inference examples | ~50–170 ms |

Measurements exclude language model generation and external tool calls.

Local inference avoids additional vision API costs and allows the feature to operate independently of hosted multimodal models.

## 8. Running the Feature

From the project root:

```bash
python3 -m streamlit run app/Home.py
```

Open the AI Assistant, select an assistant engine, attach a supported pet photograph, and submit a text question.

The computer vision dependencies are PyTorch, TorchVision, Ultralytics, and Pillow.

## 9. Future Improvements

Potential improvements include:

- Expanding breed coverage and improving unsupported-breed recognition.
- Evaluating the complete pipeline on an independent real-world image dataset.
- Calibrating detection and classification thresholds.
- Supporting individual identification of multiple pets in a single photograph.
- Improving breed label mappings with external breed information providers.
- Completing live Local Qwen integration testing.
- Reviewing Ultralytics licensing requirements before commercial distribution.
