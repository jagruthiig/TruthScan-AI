# TruthScan AI

[![CI](https://github.com/jagruthiig/TruthScan-AI/actions/workflows/ci.yml/badge.svg)](https://github.com/jagruthiig/TruthScan-AI/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![React](https://img.shields.io/badge/Frontend-React%20%2B%20TypeScript-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)

TruthScan AI is a full-stack image-classification application that predicts whether an uploaded image belongs to the model's **REAL** or **FAKE** class.

It combines a React + TypeScript interface, a FastAPI inference service, and a trained TensorFlow/Keras model. The repository includes API tests, CI checks, and a command-line evaluation script for measuring performance on a separately prepared held-out dataset.

> **Important:** a model prediction or confidence score is not proof of image authenticity. The repository does not claim a measured accuracy because a documented, genuinely held-out evaluation result has not yet been published. Treat this as an educational classifier, not a forensic verification system.

## Features

- Upload a JPG or PNG image through the browser.
- Classify the image as REAL or FAKE using the trained model.
- Display model output scores and class probabilities.
- Validate uploaded image content and enforce a configurable upload-size limit.
- Expose a FastAPI health endpoint and interactive API documentation.
- Configure allowed frontend origins through an environment variable.
- Run backend API tests and frontend lint/build checks.
- Evaluate a trained model using a separate held-out image directory.

## Architecture

```text
User
 |
 v
React + TypeScript frontend
 |
 | multipart/form-data image upload
 v
FastAPI inference API
 |
 v
Image validation and decoding
 |
 v
OpenCV / NumPy preprocessing
 |
 v
Resize to 128 x 128 and MobileNetV2 preprocessing
 |
 v
TensorFlow / Keras classifier
 |
 v
REAL / FAKE scores
 |
 v
JSON response to frontend
```

## Technology stack

| Layer | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite, Tailwind CSS |
| API | Python, FastAPI, Uvicorn |
| Model | TensorFlow, Keras, CNN |
| Image processing | OpenCV, NumPy, Pillow |
| Quality | pytest, frontend lint/build, GitHub Actions |

## Prediction workflow

1. The user uploads an image.
2. FastAPI validates the upload and decodes the image.
3. OpenCV converts the image from BGR to RGB.
4. The image is resized to 128 × 128 pixels.
5. MobileNetV2 preprocessing is applied.
6. The trained TensorFlow/Keras model performs inference.
7. The API returns the predicted class and output-derived scores.

The current threshold maps scores greater than or equal to 0.5 to REAL and scores below 0.5 to FAKE. These scores are model outputs, not calibrated probabilities or proof of authenticity.

## API

| Endpoint | Purpose |
|---|---|
| `GET /` | Basic API status |
| `GET /health` | Lightweight service/model-file health check |
| `GET /docs` | Interactive OpenAPI documentation |
| `POST /predict` | Accept an image and return the model prediction |

The prediction endpoint accepts `multipart/form-data` with a `file` image field.

The API accepts one image per request and defaults to a **10 MiB** upload limit. Invalid image bytes return HTTP 415, empty uploads return HTTP 400, and oversized uploads return HTTP 413.

## Run locally

Requirements: Python 3.11+, Node.js, and the trained model file at `backend/real_fake_detector.keras`.

Clone the repository:

```bash
git clone https://github.com/jagruthiig/TruthScan-AI.git
cd TruthScan-AI
```

### 1. Start the backend

```bash
cd backend
python -m venv .venv
```

Activate the environment:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install dependencies and start the API:

```bash
python -m pip install -r requirements.txt
uvicorn main:app --reload
```

The API runs locally at http://127.0.0.1:8000.

### 2. Start the frontend

Open a second terminal from the repository root:

```bash
cd frontend
npm ci
npm run dev
```

Vite prints the local frontend URL in the terminal.

## Configuration

The backend supports these environment variables:

| Variable | Default | Purpose |
|---|---|---|
| `TRUTHSCAN_ALLOWED_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | Comma-separated frontend origins allowed by CORS |
| `MAX_UPLOAD_BYTES` | `10485760` | Maximum accepted upload size in bytes |

Example for Windows PowerShell, run from the `backend/` directory:

```powershell
$env:TRUTHSCAN_ALLOWED_ORIGINS = "http://localhost:5173"
$env:MAX_UPLOAD_BYTES = "10485760"
uvicorn main:app --reload
```

The model is loaded lazily on the first prediction request and cached for later requests.

## Tests and quality checks

Run backend API tests from `backend/`:

```bash
python -m pip install -r requirements.txt
python -m pytest -q
```

Run frontend checks from `frontend/`:

```bash
npm ci
npm run lint
npm run build
```

The API tests mock model inference and verify the response contract, invalid-image handling, empty uploads, and upload-size enforcement. They do not measure classifier accuracy.

## Held-out model evaluation

The repository includes `backend/evaluate.py` for evaluating an existing trained model against a separate test set. Keep training and validation images out of this directory.

Expected layout:

```text
backend/
  dataset/
    test/
      FAKE/
      REAL/
```

Run from the `backend/` directory:

```bash
python evaluate.py --data-dir dataset/test --output reports/test-metrics.json
```

The report includes accuracy, REAL-class precision/recall/F1, ROC-AUC when both classes are present, a labeled confusion matrix, and a class-wise classification report. The script evaluates the supplied data; it does not train or modify the model.

Do not publish performance claims until you have run this evaluation on a genuinely held-out dataset with documented provenance and split methodology.

## Limitations and future work

- A binary prediction cannot establish image provenance or authenticity.
- No measured held-out accuracy is currently published.
- Performance may vary across image sources, compression levels, generators, and unseen data.
- Potential extensions include larger and more diverse datasets, Grad-CAM visualizations, batch inference, and further robustness evaluation.

## Maintainer

[GitHub profile](https://github.com/jagruthiig)
