import subprocess
import sys
import os
from pathlib import Path
import torch
from transformers import AutoProcessor, BitsAndBytesConfig

packages = [
    "transformers>=4.57.0",
    "accelerate",
    "bitsandbytes",
    "pillow",
    "langchain-core",
    "requests",
]
subprocess.check_call(
    [sys.executable, "-m", "pip", "install", "--quiet", "--upgrade", *packages]
)

try:
    from transformers import AutoModelForMultimodalLM
except ImportError as exc:
    raise RuntimeError(
        "AutoModelForMultimodalLM unavailable. Update Transformers, "
        "restart the runtime if necessary, and retry."
    ) from exc

MODEL_ID = "Qwen/Qwen3.5-4B"
CACHE_DIR = os.environ.get(
    "HF_HOME", "/content/hf_cache" if Path("/content").exists() else "./hf_cache"
)

if not torch.cuda.is_available():
    raise RuntimeError("A CUDA GPU is required for this 4-bit setup.")

if "model" in globals() and "processor" in globals():
    print("Reusing the model already loaded in this notebook kernel.")
else:
    quantization_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_use_double_quant=True,
    )

    processor = AutoProcessor.from_pretrained(MODEL_ID, cache_dir=CACHE_DIR)
    model = AutoModelForMultimodalLM.from_pretrained(
        MODEL_ID,
        quantization_config=quantization_config,
        device_map="auto",
        dtype=torch.float16,
        cache_dir=CACHE_DIR,
        low_cpu_mem_usage=True,
    )
    model.eval()

tokenizer = processor.tokenizer