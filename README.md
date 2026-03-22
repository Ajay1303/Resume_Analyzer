# 📄 AI Resume Analyzer & Matcher

Analyze resume quality, extract skills, and match against job descriptions using NLP + Groq Llama 3.

## Setup

### 1. Unzip and enter folder
```bash
cd resume-analyzer
```

### 2. Create virtual environment
```bash
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Download spaCy model
```bash
python -m spacy download en_core_web_sm
```

### 5. Create .env file
```bash
cp .env.example .env
# Add your free Groq key from https://console.groq.com
```

### 6. Run FastAPI backend (Terminal 1)
```bash
uvicorn app.main:app --reload
```

### 7. Run Streamlit UI (Terminal 2)
```bash
streamlit run streamlit_app.py
```

Open http://localhost:8501

## API Endpoints
- `POST /api/upload` — Upload PDF/DOCX resume
- `POST /api/match` — Match resume vs job description
- Docs: http://localhost:8000/docs
