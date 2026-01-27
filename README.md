# AI Document Extractor

This repository contains a modular AI-powered document extraction system built using InternVL, FastAPI, and Streamlit.

The system is designed with a clear separation between inference, backend orchestration, and user interface, making it deployment-ready and easy to scale.

---

## Architecture Overview

The project is split into three independent components:

### 1. Inference Service (GPU)
- Loads the InternVL model once at startup
- Performs OCR and structured data extraction from PDFs
- Exposes a FastAPI endpoint: `/extract_pdf`
- Intended to run on a GPU-enabled machine

### 2. Backend Service
- Acts as a bridge between UI and inference service
- Forwards PDF files to the inference API
- Abstracts inference endpoint configuration
- Does not contain any ML logic

### 3. User Interface
- Built using Streamlit
- Provides a client-friendly document upload and results view
- Communicates only with the backend service

---

## Folder Structure
TRIALS/
├── backend/ # API bridge service
│ ├── main.py
│ ├── config.json
│ └── requirements.txt
│
├── colab_backend/ # GPU inference service
│ ├── inference_server.py
│ └── requirements.txt
│
├── ui/ # Streamlit UI
│ ├── app.py
│ └── requirements.txt
│
├── .gitignore
└── README.md


---

## Configuration

### backend/config.json

This file defines where the inference service is running.

Example:
```json
{
  "COLAB_URL": "http://<gpu-host>:8000"
}
```

### Environment Variables

Copy `.env.example` to `.env` and configure:

```bash
# Backend Service
BACKEND_HOST=127.0.0.1
BACKEND_PORT=8001

# UI Service
BACKEND_URL=http://127.0.0.1:8001/run-ocr

# Inference Service  
INFERENCE_HOST=0.0.0.0
INFERENCE_PORT=8000

# Config Path (optional)
CONFIG_PATH=backend/config.json

# Logging
LOG_LEVEL=INFO
```

---

## Getting Started

### Prerequisites

- Python 3.8+
- GPU with CUDA support (for inference service)
- pip or conda

### Local Setup (Development)

1. **Clone and install dependencies**
   ```bash
   git clone <repo>
   cd streamlit_ocr
   ```

2. **Start the Inference Service** (on GPU machine)
   ```bash
   cd colab_backend
   pip install -r requirements.txt
   export INFERENCE_PORT=8000
   python inference_server.py
   ```
   Output: `✓ Model loaded successfully`

3. **Start the Backend Service** (separate terminal)
   ```bash
   cd backend
   pip install -r requirements.txt
   export BACKEND_PORT=8001
   export CONFIG_PATH=config.json
   python main.py
   ```
   Output: `Uvicorn running on http://127.0.0.1:8001`

4. **Start the UI** (separate terminal)
   ```bash
   cd ui
   pip install -r requirements.txt
   export BACKEND_URL=http://127.0.0.1:8001/run-ocr
   streamlit run app.py
   ```
   Output: Opens browser at `http://localhost:8501`

### Health Checks

- Inference: `curl http://localhost:8000/`
- Backend: `curl http://localhost:8001/`
- UI: Browser at `http://localhost:8501`

---

## Deployment

### Production Notes

- The inference service is fully independent and can be deployed on any GPU-enabled VM or container
- The backend and UI can be deployed separately or containerized together
- No notebook-specific or tunneling dependencies are required
- Model weights are loaded once at startup and reused across requests
- All services expose health check endpoints at `/`

### Troubleshooting

| Issue | Solution |
|-------|----------|
| Model loading fails | Ensure CUDA/GPU is available, check `LOG_LEVEL=DEBUG` for details |
| Connection refused | Verify services are running and ports match config |
| Timeout errors | Increase PDF processing timeout or reduce image DPI |
| Config not found | Set `CONFIG_PATH` environment variable or use default location |