from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import requests
import os
import uvicorn
import json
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

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def load_config():
    config_path = os.getenv("CONFIG_PATH", os.path.join(os.path.dirname(__file__), "config.json"))
    try:
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Config file not found at {config_path}")
        
        with open(config_path, "r") as f:
            config = json.load(f)
        
        # Validate required fields
        if "COLAB_URL" not in config:
            raise ValueError("config.json must contain 'COLAB_URL' field")
        
        if not config["COLAB_URL"] or "<" in config["COLAB_URL"]:
            raise ValueError(f"COLAB_URL is not configured properly: {config['COLAB_URL']}")
        
        logger.info(f"✓ Config loaded from {config_path}")
        return config
    except (json.JSONDecodeError, FileNotFoundError, ValueError) as e:
        logger.error(f"✗ Config error: {e}")
        raise

CONFIG = load_config()
COLAB_URL = CONFIG["COLAB_URL"]
logger.info(f"Inference service URL: {COLAB_URL}")

@app.get("/")
def health():
    logger.debug("Health check requested")
    return {"status": "ok", "message": "Backend running ✅"}

@app.post("/run-ocr")
async def run_ocr(file: UploadFile = File(...)):
    logger.info(f"Processing file: {file.filename}")
    try:
        pdf_bytes = await file.read()
        logger.debug(f"File size: {len(pdf_bytes)} bytes")

        r = requests.post(
            f"{COLAB_URL}/extract_pdf",
            files={"file": (file.filename, pdf_bytes, "application/pdf")},
            timeout=600
        )

        if r.status_code != 200:
            logger.error(f"Inference service error: {r.status_code} - {r.text[:100]}")
            return {
                "status": "error",
                "colab_status": r.status_code,
                "colab_response": r.text
            }

        logger.info(f"✓ File processed successfully: {file.filename}")
        return r.json()

    except requests.exceptions.Timeout:
        logger.error("Inference service timeout (600s)")
        return {"status": "error", "message": "Inference service timeout (600s)"}
    except requests.exceptions.ConnectionError as e:
        logger.error(f"Cannot connect to inference service at {COLAB_URL}: {e}")
        return {"status": "error", "message": "Cannot connect to inference service. Check COLAB_URL config."}
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    port = int(os.getenv("BACKEND_PORT", "8001"))
    host = os.getenv("BACKEND_HOST", "127.0.0.1")
    logger.info(f"Starting backend service on {host}:{port}")
    uvicorn.run("main:app", host=host, port=port)
