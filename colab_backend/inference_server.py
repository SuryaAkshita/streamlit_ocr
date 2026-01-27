import os, io, gc, json, time, re
from datetime import datetime
from queue import Queue
from threading import Thread
import logging
import sys

# Configure logging
log_level = os.getenv("LOG_LEVEL", "INFO")
logging.basicConfig(
    level=getattr(logging, log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

import torch
from PIL import Image
from pdf2image import convert_from_bytes
import torchvision.transforms as T
from torchvision.transforms.functional import InterpolationMode
from transformers import AutoTokenizer, AutoModel, BitsAndBytesConfig
from tqdm import tqdm

from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
import uvicorn

# --------------------------------------------------
# ENV CONFIG (UNCHANGED)
# --------------------------------------------------
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["CUDA_LAUNCH_BLOCKING"] = "0"
os.environ["INTERNVL_USE_FLASH_ATTN"] = "0"

# --------------------------------------------------
# MODEL CONFIG (UNCHANGED)
# --------------------------------------------------
MODEL_PATH = "OpenGVLab/InternVL2_5-4B-MPO"
generation_config = dict(max_new_tokens=768, do_sample=False)

IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
DTYPE = torch.bfloat16 if torch.cuda.is_available() and torch.cuda.get_device_capability()[0] >= 8 else torch.float16

torch.backends.cudnn.benchmark = True
if hasattr(torch, "set_float32_matmul_precision"):
    torch.set_float32_matmul_precision("medium")

torch.backends.cuda.matmul.allow_tf32 = True
torch.backends.cudnn.allow_tf32 = True

# --------------------------------------------------
# LOAD MODEL ONCE
# --------------------------------------------------
try:
    print("Loading tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH, trust_remote_code=True)
    print("✓ Tokenizer loaded")

    print("Loading model...")
    quantization_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_compute_dtype=torch.bfloat16,
        bnb_4bit_use_double_quant=True,
        bnb_4bit_quant_type="nf4"
    )

    model = AutoModel.from_pretrained(
        MODEL_PATH,
        trust_remote_code=True,
        torch_dtype=DTYPE,
        quantization_config=quantization_config,
        device_map="auto",
        low_cpu_mem_usage=True,
        use_flash_attn=False
    ).eval()

    print("✓ Model loaded successfully")
except Exception as e:
    print(f"✗ Failed to load model: {e}")
    raise RuntimeError(f"Model initialization failed: {e}")

# --------------------------------------------------
# UTILS (UNCHANGED)
# --------------------------------------------------
def clean_model_json(text: str) -> str:
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.I | re.M)
    cleaned = re.sub(r"\s*```$", "", cleaned, flags=re.M)
    cleaned = cleaned.replace("```", "")
    first, last = cleaned.find("{"), cleaned.rfind("}")
    if first != -1 and last != -1:
        cleaned = cleaned[first:last + 1]
    cleaned = re.sub(r",\s*([}\]])", r"\1", cleaned)
    return cleaned.strip()

def try_parse_json_strict(obj):
    try:
        return json.loads(clean_model_json(obj)), True
    except:
        return obj, False

def remove_empty_values(data):
    if isinstance(data, dict):
        return {k: remove_empty_values(v) for k, v in data.items() if v not in ("", None, [], {})}
    if isinstance(data, list):
        return [remove_empty_values(i) for i in data if i not in ("", None, [], {})]
    return data

# --------------------------------------------------
# IMAGE PREPROCESSING (UNCHANGED)
# --------------------------------------------------
def build_transform(size):
    return T.Compose([
        T.Resize((size, size), interpolation=InterpolationMode.BICUBIC),
        T.ToTensor(),
        T.Normalize(IMAGENET_MEAN, IMAGENET_STD),
    ])

def load_image(image):
    if image.mode != "RGB":
        image = image.convert("RGB")
    transform = build_transform(448)
    return torch.stack([transform(image)])

# --------------------------------------------------
# INFERENCE
# --------------------------------------------------
def internvl_chat(pixels, prompt):
    with torch.no_grad():
        out, _ = model.chat(
            tokenizer,
            pixels,
            prompt,
            generation_config,
            history=None,
            return_history=True
        )
    return out

# --------------------------------------------------
# FASTAPI APP
# --------------------------------------------------
app = FastAPI()

@app.get("/")
def health():
    logger.debug("Health check requested")
    return {"status": "ok"}

@app.post("/extract_pdf")
async def extract_pdf(file: UploadFile = File(...)):
    logger.info(f"Processing PDF: {file.filename}")
    try:
        pdf_bytes = await file.read()
        logger.debug(f"PDF size: {len(pdf_bytes)} bytes")
        
        images = convert_from_bytes(pdf_bytes, dpi=200)
        logger.info(f"Converted PDF to {len(images)} page(s)")

        pages = []
        for idx, img in enumerate(images, start=1):
            logger.debug(f"Processing page {idx}")
            pixels = load_image(img).to(DEVICE, DTYPE)
            resp = internvl_chat(pixels, "Extract structured JSON")
            parsed, ok = try_parse_json_strict(resp)

            pages.append({
                "page": idx,
                "data": parsed if ok else resp
            })

        logger.info(f"✓ Successfully extracted data from {len(pages)} page(s)")
        return {
            "document": {
                "file_name": file.filename,
                "total_pages": len(pages),
                "extracted_at": datetime.now().isoformat()
            },
            "pages": pages
        }

    except Exception as e:
        logger.error(f"Extraction error: {e}")
        return JSONResponse(status_code=500, content={"error": str(e)})

if __name__ == "__main__":
    port = int(os.getenv("INFERENCE_PORT", "8000"))
    host = os.getenv("INFERENCE_HOST", "0.0.0.0")
    logger.info(f"Starting inference service on {host}:{port}")
    uvicorn.run("inference_server:app", host=host, port=port)