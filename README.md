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

How to Run (Local / Dev): 

1. Start the Inference Service (GPU machine)
    cd colab_backend
    pip install -r requirements.txt
    uvicorn inference_server:app --host 0.0.0.0 --port 8000

2. Start the Backend Service
    cd backend
    pip install -r requirements.txt
    uvicorn main:app --reload --port 8001

3. Start the UI
    cd ui
    pip install -r requirements.txt
    streamlit run app.py

Deployment Notes: 

The inference service is fully independent and can be deployed on any GPU-enabled VM or container.
The backend and UI can be deployed separately or containerized together.
No notebook-specific or tunneling dependencies are required.
Model weights are loaded once and reused across requests.