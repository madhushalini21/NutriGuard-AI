# 🥗 NutriGuard AI

An AI-powered food ingredient and nutrition analyzer that helps users understand the health impact of packaged food products by combining OCR, Large Language Models (Gemini), Retrieval-Augmented Generation (RAG), and Vector Search (Qdrant).

---

# 📌 Project Overview

NutriGuard AI allows users to upload an image of a packaged food label. The system extracts text using OCR, identifies ingredients and nutrition information using Gemini AI, retrieves health-related knowledge from a vector database, and generates an intelligent health analysis report.

---

# ✨ Features

- 📷 Upload food package images
- 🔍 OCR-based text extraction (EasyOCR)
- 🤖 AI-powered ingredient extraction (Google Gemini)
- 📚 Nutrition knowledge base
- 🔎 Semantic search using Sentence Transformers
- 🗄️ Vector database using Qdrant
- 🥗 Health score generation
- ⚠️ Disease risk identification
- 💡 Personalized health recommendations
- 🖥️ Interactive Streamlit frontend
- 🚀 FastAPI backend

---

# 🏗️ System Architecture

```
                User
                  │
                  ▼
        Upload Food Image
                  │
                  ▼
            Streamlit UI
                  │
                  ▼
              FastAPI API
                  │
                  ▼
              EasyOCR
                  │
                  ▼
           Gemini AI Parser
                  │
                  ▼
      Structured Ingredient Data
                  │
                  ▼
      Sentence Transformer Embeddings
                  │
                  ▼
          Qdrant Vector Database
                  │
                  ▼
         Retrieval-Augmented Generation
                  │
                  ▼
      AI Health Recommendation Report
```

---

# 📂 Project Structure

```
NutriGuard AI/
│
├── app/
│   ├── api/
│   ├── config/
│   ├── llm/
│   ├── models/
│   ├── ocr/
│   ├── parser/
│   ├── rag/
│   ├── services/
│   └── main.py
│
├── datasets/
│
├── frontend/
│   └── app.py
│
├── uploads/
│
├── vector_db/
│
├── requirements.txt
│
├── README.md
│
└── .env
```

---

# 🛠️ Technologies Used

## Backend

- FastAPI
- Python

## Frontend

- Streamlit

## OCR

- EasyOCR

## AI

- Google Gemini API

## RAG

- Sentence Transformers
- Qdrant Vector Database

## Machine Learning

- Hugging Face Sentence Transformers

## Data

- Pandas
- NumPy

---

# 📦 Installation

## Clone Repository

```bash
git clone https://github.com/yourusername/NutriGuard-AI.git

cd NutriGuard-AI
```

---

## Create Virtual Environment

Windows

```bash
python -m venv venv
```

Activate

```bash
venv\Scripts\activate
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Environment Variables

Create a `.env` file.

```
GOOGLE_API_KEY=YOUR_GEMINI_API_KEY

QDRANT_HOST=localhost

QDRANT_PORT=6333
```

---

# Start Qdrant

Using Docker

```bash
docker run -d --name nutriguard-qdrant \
-p 6333:6333 \
-p 6334:6334 \
qdrant/qdrant
```

Verify

```
http://localhost:6333/dashboard
```

---

# Run Backend

```bash
python -m uvicorn app.main:app --reload
```

Swagger

```
http://127.0.0.1:8000/docs
```

---

# Run Streamlit Frontend

```bash
streamlit run frontend/app.py
```

---

# Workflow

```
Food Image

↓

OCR

↓

Gemini AI

↓

Ingredients

↓

Knowledge Retrieval

↓

Health Analysis

↓

Health Score

↓

Recommendations
```

---

# Example Output

```json
{
  "product_name": "Oreo Original",

  "ingredients": [
    "Sugar",
    "Palm Oil",
    "Vanillin"
  ],

  "health_score": 7.5,

  "high_risk_ingredients": [
    "Sugar"
  ],

  "disease_risks": [
    "Diabetes"
  ],

  "recommendation": "Consume occasionally.",

  "better_alternatives": [
    "Whole Grain Biscuits"
  ]
}
```

---

# Modules

### Image Upload

Accepts food package images.

### OCR Module

Extracts text using EasyOCR.

### Gemini Parser

Converts OCR text into structured JSON.

### Knowledge Base

Stores ingredient health information.

### Vector Search

Uses Sentence Transformers and Qdrant for semantic retrieval.

### Health Analyzer

Calculates:

- Health Score
- Disease Risks
- Ingredient Risk Levels
- Recommendations

### Streamlit Dashboard

Displays:

- Product Information
- Ingredients
- Nutrition
- Health Score
- AI Recommendation

---

# Future Enhancements

- User authentication
- Barcode scanning
- Multi-language OCR
- Personalized diet recommendations
- PDF health report generation
- Mobile application
- Cloud deployment
- Nutrition history dashboard

---

# Applications

- Healthcare
- Nutrition Guidance
- Fitness Tracking
- Food Safety
- Smart Grocery Shopping
- Diabetes Management

---

# Learning Outcomes

This project demonstrates:

- FastAPI Development
- Streamlit UI
- OCR Integration
- Large Language Models
- Retrieval-Augmented Generation
- Vector Databases
- Semantic Search
- AI-powered Recommendation Systems
- Docker Deployment

---

# Author

**Madhushalini Karinga**

Mtech Computer Science Engineering


---

# License

This project is developed for educational and research purposes.