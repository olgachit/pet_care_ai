import os
import threading
from pathlib import Path

import torch
from transformers import AutoProcessor, BitsAndBytesConfig

try:
    from transformers import AutoModelForMultimodalLM
except ImportError as exc:
    raise RuntimeError(
        "AutoModelForMultimodalLM is unavailable. "
        "Install a compatible Transformers version and restart."
    ) from exc


# Model configuration
MODEL_ID = "Qwen/Qwen3.5-4B"

def get_model_directory():
    """Resolve the model directory for Colab or local development."""

    configured_path = os.getenv("PETCARE_QWEN_MODEL_DIR")

    if configured_path:
        return Path(configured_path).expanduser()

    if Path("/content/drive/MyDrive").exists():
        return (
            Path("/content/drive/MyDrive")
            / "PetCare_AI"
            / "models"
            / "Qwen3.5-4B"
        )

    project_root = Path(__file__).resolve().parents[2]

    return project_root / "models" / "Qwen3.5-4B"


MODEL_DIR = get_model_directory()

def get_huggingface_token():
    """Retrieve Hugging Face token from environment or Colab Secrets."""

    token = os.getenv("HF_TOKEN")

    if token:
        return token

    try:
        from google.colab import userdata
        return userdata.get("HF_TOKEN")
    except (ImportError, ModuleNotFoundError):
        return None
    except Exception:
        return None
    
# Shared resources (populated only by load_qwen_model)
_model = None
_processor = None
_tokenizer = None

_load_lock = threading.Lock()


def is_qwen_loaded():
    """Return whether the Qwen model has been loaded successfully."""
    return _model is not None and _processor is not None


def get_qwen_resources():
    """Return loaded resources without triggering model loading."""

    if not is_qwen_loaded():
        raise RuntimeError(
            "Local Qwen is not ready. "
            "Wait for the application startup preloader to finish."
        )

    return _model, _processor, _tokenizer


def load_qwen_model():
    """Load Qwen3.5-4B using 4-bit NF4 quantization."""

    global _model, _processor, _tokenizer

    # Prevent duplicate model loading.
    with _load_lock:

        if is_qwen_loaded():
            print("Qwen model already loaded. Reusing existing resources.")
            return get_qwen_resources()

        # Check GPU availability.
        if not torch.cuda.is_available():
            raise RuntimeError(
                "CUDA GPU unavailable. "
                "Enable a GPU runtime before loading Local Qwen."
            )

        print("GPU:", torch.cuda.get_device_name(0))
        print("Loading Qwen3.5-4B...")
        print("Model directory:", MODEL_DIR)

        # Check model directory.
        if not MODEL_DIR.is_dir():
            raise FileNotFoundError(
                f"Model directory not found: {MODEL_DIR}. "
                "Check that Google Drive is mounted."
            )

        required_files = [
            "config.json",
            "tokenizer.json",
            "model.safetensors.index.json",
        ]

        missing_files = [
            name for name in required_files
            if not (MODEL_DIR / name).is_file()
        ]

        if missing_files:
            raise FileNotFoundError(
                f"Missing model files: {missing_files}"
            )

        # Retrieve Hugging Face token securely.
        hf_token = get_huggingface_token()

        if not hf_token:
            raise ValueError(
                "HF_TOKEN is not available in the environment. "
                "Load it from Colab Secrets before starting the application."
            )

        # Configure 4-bit NF4 quantization.
        quantization_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.float16,
            bnb_4bit_use_double_quant=True,
        )

        # Load processor from the persistent local directory.
        processor = AutoProcessor.from_pretrained(
            str(MODEL_DIR),
            token=hf_token,
            local_files_only=True,
        )

        # Load quantized model from the persistent local directory.
        model = AutoModelForMultimodalLM.from_pretrained(
            str(MODEL_DIR),
            token=hf_token,
            local_files_only=True,
            quantization_config=quantization_config,
            device_map="auto",
            dtype=torch.float16,
            low_cpu_mem_usage=True,
        )

        model.eval()

        tokenizer = processor.tokenizer

        # Publish resources only after successful initialization.
        _processor = processor
        _model = model
        _tokenizer = tokenizer

        allocated_memory = torch.cuda.memory_allocated(0) / 1024**3

        print("Qwen3.5-4B loaded successfully.")
        print(f"GPU memory allocated: {allocated_memory:.2f} GB")
        print("Device map:", getattr(model, "hf_device_map", "Unavailable"))

        return get_qwen_resources()
