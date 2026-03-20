# لمجتي - Lamjati

## تطبيق تحليل الوجبات المدرسية بالذكاء الاصطناعي

**لمجتي** هو تطبيق ذكي باللغة العربية يساعد الأهل والمعلمين على تقييم الوجبات المدرسية الخفيفة للأطفال من عمر 6 إلى 12 سنة. يقوم التطبيق بتحليل صورة الوجبة وتقديم تقييم صحي شامل مع نصائح غذائية مخصصة.

---

## Table of Contents

- [What Does This App Do?](#what-does-this-app-do)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Architecture Overview](#architecture-overview)
- [Setup & Installation](#setup--installation)
- [Configuration](#configuration)
- [Running the App](#running-the-app)
- [Deployment (Free)](#deployment-free)
- [How It Works (Technical Deep Dive)](#how-it-works-technical-deep-dive)
- [File-by-File Documentation](#file-by-file-documentation)
- [Troubleshooting](#troubleshooting)

---

## What Does This App Do?

1. **Upload a photo** of a child's school snack (or take one with your camera)
2. **AI analyzes the image** using a vision-language model via Ollama Cloud
3. **Get results in Arabic**, including:
   - Whether the snack is **healthy or unhealthy**
   - A list of **identified contents/ingredients**
   - **Nutritional notes** about the snack
   - **Dietary advice** tailored for children aged 6-12
   - A **confidence level** for the analysis

---

## Features

- Full **Arabic RTL** (Right-to-Left) user interface
- **Image upload** (JPG, JPEG, PNG, WEBP) or **camera capture**
- AI-powered food recognition and nutritional analysis
- Color-coded health assessment (green = healthy, red = unhealthy)
- **Retry logic** (3 attempts with exponential backoff) for reliable AI responses

---

## Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| UI | **Streamlit** | Web UI with Arabic RTL support |
| AI Model | **Ollama Cloud** | Vision-language model for image analysis |
| Vision Model | **qwen3-vl:235b-instruct** | 235B parameter multimodal model |
| Image Processing | **Pillow (PIL)** | Image validation, resizing, format conversion |
| API Client | **ollama** (Python SDK) | Official Ollama client for API communication |

---

## Project Structure

```
pp1/
├── .env                        # Environment variables (API keys, model config)
├── .gitignore                  # Git ignore rules (protects .env, venv, etc.)
├── requirements.txt            # Python dependencies
└── streamlit_app.py            # Main application (all-in-one)
```

---

## Architecture Overview

```
User Browser  -->  Streamlit (streamlit_app.py)  -->  Ollama Cloud API
                   [UI + Logic + AI calls]             [qwen3-vl:235b-instruct]
```

Everything runs in a single process. The Streamlit app handles the UI, image processing, AI calls, and response parsing directly.

---

## Setup & Installation

### Prerequisites

- **Python 3.10+** installed
- An **Ollama Cloud account** with an API key from [ollama.com/settings](https://ollama.com/settings)

### Step 1: Clone / Navigate to the project

```bash
cd C:\Users\nizar\Desktop\pp1
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

### Step 3: Activate the virtual environment

**Windows (Command Prompt):**
```bash
venv\Scripts\activate
```

**Windows (Git Bash):**
```bash
source venv/Scripts/activate
```

**macOS / Linux:**
```bash
source venv/bin/activate
```

### Step 4: Install dependencies

```bash
pip install -r requirements.txt
```

---

## Configuration

All configuration is stored in the `.env` file at the project root:

```env
# Ollama Cloud Configuration
OLLAMA_API_KEY=your_api_key_here
OLLAMA_MODEL=qwen3-vl:235b-instruct
```

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OLLAMA_API_KEY` | Your Ollama API key (from [ollama.com/settings](https://ollama.com/settings)) | *(required)* |
| `OLLAMA_MODEL` | Vision model to use | `qwen3-vl:235b-instruct` |

### Getting an Ollama API Key

1. Go to [ollama.com](https://ollama.com) and create an account
2. Navigate to [ollama.com/settings](https://ollama.com/settings)
3. Generate an API key
4. Copy the key into `.env` as `OLLAMA_API_KEY`

> **Security:** Never commit `.env` to Git. It's already in `.gitignore`.

---

## Running the App

```bash
streamlit run streamlit_app.py
```

Open your browser at **http://localhost:8501**

---

## Deployment (Free)

### Streamlit Community Cloud

#### Step 1: Push to GitHub

```bash
git init
git add .
git commit -m "Initial commit - لمجتي app"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/lamjati.git
git push -u origin main
```

#### Step 2: Deploy on Streamlit Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Sign in with your GitHub account
3. Click **"New app"**
4. Select your repository, branch (`main`), and main file (`streamlit_app.py`)
5. In **"Advanced settings"**, add your secrets:

```toml
OLLAMA_API_KEY = "your_api_key_here"
OLLAMA_MODEL = "qwen3-vl:235b-instruct"
```

6. Click **"Deploy"**

Your app will be live at `https://your-app-name.streamlit.app`

---

## How It Works (Technical Deep Dive)

### 1. Image Upload

The user uploads an image or captures one via camera. Streamlit's `st.file_uploader` and `st.camera_input` widgets handle this, accepting JPG, JPEG, PNG, and WEBP formats.

### 2. Image Processing (`process_image`)

Before sending to the AI model, the image is:

1. **Validated** — Pillow opens the image to verify it's a valid image file
2. **Resized** — Thumbnailed to max 1024x1024 pixels (preserves aspect ratio). This reduces bandwidth and speeds up AI processing without losing meaningful detail
3. **Format converted** — RGBA images are converted to RGB (removes transparency). Saved as JPEG at 85% quality for optimal size/quality balance

### 3. AI Analysis (Ollama Cloud API)

The processed image is sent to **Ollama Cloud** using the official `ollama` Python SDK:

```python
client = Client(
    host="https://ollama.com",
    headers={"Authorization": f"Bearer {API_KEY}"},
)

response = client.chat(
    model="qwen3-vl:235b-instruct",
    messages=[{
        "role": "user",
        "content": ANALYSIS_PROMPT,
        "images": [image_bytes],
    }],
)
```

The **Arabic prompt** instructs the model to act as a child nutrition expert and respond in a structured format with these sections:
- **التقييم** (Assessment): healthy or unhealthy
- **المحتويات** (Contents): list of identified items
- **ملاحظات غذائية** (Nutritional Notes): nutritional summary
- **نصائح** (Advice): dietary recommendations for children 6-12
- **الثقة** (Confidence): high, medium, or low

### 4. Retry Logic

If the AI call fails (network issues, timeouts, server errors), the app retries up to **3 times** with **exponential backoff**:

- Attempt 1: immediate
- Attempt 2: wait 2 seconds, then retry
- Attempt 3: wait 4 seconds, then retry
- If all 3 fail: show error to user

### 5. Response Parsing (`parse_response`)

The AI returns free-text Arabic. The parser:

1. Uses **regex** to extract each section by its Arabic header label
2. Splits the contents section into a **list** by newlines and bullet characters (`-`, `•`)
3. Determines `is_healthy` by checking if the assessment contains "صحي" but NOT "غير صحي"
4. Normalizes the confidence value to one of: عالية (high), متوسطة (medium), منخفضة (low)
5. Provides **fallback defaults** if any section is missing

### 6. Results Display

Results are rendered as styled HTML cards injected via `st.markdown(unsafe_allow_html=True)`:

| Card | Color Accent | Purpose |
|------|-------------|---------|
| Health Assessment | Green (healthy) / Red (unhealthy) | Overall verdict |
| Contents | Blue | List of identified food items |
| Nutritional Notes | Blue | Nutritional analysis |
| Dietary Advice | Yellow | Recommendations for children |

### 7. RTL Arabic Layout

Streamlit has no native RTL support. The app injects custom CSS that:
- Sets `direction: rtl` and `text-align: right` on all Streamlit containers
- Applies RTL to the sidebar
- Uses `border-right` (not `border-left`) for accent borders, which appears on the right side in RTL

---

## File-by-File Documentation

### `streamlit_app.py` — Main Application

The all-in-one application file. Contains:

- **`get_ollama_client()`** — Creates and caches the Ollama Cloud client (cached with `@st.cache_resource` so it's reused across reruns)
- **`process_image()`** — Validates, resizes (max 1024x1024), converts RGBA to RGB, outputs JPEG at 85% quality
- **`analyze_snack()`** — Orchestrates the full pipeline: process image -> call Ollama with retry logic (3 attempts, exponential backoff) -> parse response
- **`parse_response()`** — Regex-based parser that extracts structured data from Arabic text into a dictionary with fields: `is_healthy`, `health_label`, `contents`, `nutritional_notes`, `advice`, `confidence`
- **UI section** — RTL Arabic CSS injection, sidebar with app info and disclaimer, image upload/camera input, analyze button with spinner, styled result cards

### `.env` — Environment Configuration

Stores sensitive configuration (API keys) and model settings. **Never committed to Git.**

### `requirements.txt` — Dependencies

| Package | Purpose |
|---------|---------|
| `python-dotenv` | Loads `.env` into environment variables |
| `ollama` | Official Ollama Python SDK for API communication |
| `streamlit` | Web UI framework |
| `Pillow` | Image processing (resize, validate, convert) |

### `.gitignore` — Git Ignore Rules

Protects sensitive and generated files from being committed:
- `.env` — API keys
- `venv/` — Virtual environment
- `__pycache__/` — Python bytecode cache

---

## Troubleshooting

### "Illegal header value b'Bearer '"

**Cause:** The API key is not loaded. The `.env` file is not being read.

**Fix:** Make sure `.env` exists in the project root with `OLLAMA_API_KEY` set, and that `python-dotenv` is installed.

### "model 'X' not found (status code: 404)"

**Cause:** The specified model is not available on Ollama Cloud.

**Fix:** Run this to list available models:
```python
from ollama import Client
import os
client = Client(host='https://ollama.com', headers={'Authorization': f'Bearer {os.environ["OLLAMA_API_KEY"]}'})
for m in client.list().models:
    print(m.model)
```
Then update `OLLAMA_MODEL` in `.env` with an available vision model.

### App shows error after uploading image

**Cause:** Ollama Cloud may be temporarily unavailable, or the image is too large.

**Fix:** The app retries 3 times automatically. If it still fails, try a smaller image or check your internet connection.

### RTL text not displaying correctly

**Cause:** Browser font support.

**Fix:** The app uses `Segoe UI`, `Tahoma`, and `Arial` which support Arabic on most systems. If issues persist, try a different browser.

---

## License

This project is for educational purposes.

---

> **تنبيه:** هذا التطبيق يستخدم الذكاء الاصطناعي لتقديم نصائح عامة ولا يغني عن استشارة أخصائي تغذية معتمد.
>
> **Disclaimer:** This app uses AI to provide general advice and is not a substitute for professional nutritional consultation.
