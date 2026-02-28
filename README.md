# 📄 Resume Validation API

A production-ready Flask microservice that classifies uploaded documents as **`VALID_RESUME`** or **`NOT_A_RESUME`** with a confidence score (0–100).

Designed as a **pre-validation layer for ATS systems** — it does NOT perform skill matching, job matching, resume scoring, or candidate ranking.



## 📡 API Endpoints

| Method | Endpoint | Auth Required | Description |
|--------|----------|:---:|-------------|
| `POST` | `/validate-resume` | ✅ | Upload & validate a resume |
| `GET`  | `/health` | ❌ | Health check |

---

## 🔐 Authentication

All requests to `/validate-resume` require an API key in the header:

```
x-api-key: your-secret-api-key
```

| Status Code | Meaning |
|:-----------:|---------|
| `401` | Missing `x-api-key` header |
| `403` | Invalid API key |

---

## 📤 Usage

### cURL

```bash
curl -X POST https://your-app.onrender.com/validate-resume \
     -H "x-api-key: your-api-key" \
     -F "file=@resume.pdf"
```

### Python

```python
import requests

url = "https://your-app.onrender.com/validate-resume"
headers = {"x-api-key": "your-api-key"}
files = {"file": open("resume.pdf", "rb")}

response = requests.post(url, headers=headers, files=files)
print(response.json())
```


## 📦 Response Format

### ✅ Valid Resume
```json
{
    "status": "VALID_RESUME",
    "confidence_score": 80
}
```

### ❌ Not a Resume
```json
{
    "status": "NOT_A_RESUME",
    "confidence_score": 25
}
```

### ⚠️ Error
```json
{
    "error": "Invalid file type. Only PDF and DOCX are accepted."
}
```

---

## 🧠 Validation Rules

The engine runs 6 deterministic checks (no ML):

| # | Check | Points | Required? |
|:-:|-------|:------:|:---------:|
| 1 | Document length (>200 words, >1000 chars) | 10 | No |
| 2 | Email address detected | 30 | **Yes** |
| 3 | Phone number detected | 10 | No |
| 4 | Resume sections (≥2 of: education, experience, skills…) | 20 | **Yes** |
| 5 | Career patterns (years, degrees, job titles) | 20 | **Yes** |
| 6 | Action verbs (developed, built, designed…) | 10 | No |

- **Max Score:** 100
- **Pass Threshold:** ≥ 60 → `VALID_RESUME`
- **Immediate Rejection:** No email, <2 sections, or no career patterns

---

## 🛡️ Security

- API key authentication on all validation requests
- File type restriction (PDF / DOCX only)
- File size limit (5 MB)
- `secure_filename` to prevent path traversal
- Uploaded files auto-deleted after processing
- Secrets stored in `.env` (never committed to Git)

---

## 📁 Project Structure

```
resume-validator-api/
├── app.py                  # Flask app — routes, auth, config
├── requirements.txt        # Pinned dependencies
├── .env                    # Secrets (not committed)
├── .env.example            # Template for .env
├── .gitignore              # Git ignore rules
├── README.md
└── utils/
    ├── __init__.py
    ├── file_handler.py     # File validation & secure saving
    ├── resume_parser.py    # PDF / DOCX text extraction
    ├── text_cleaner.py     # Text normalisation
    └── resume_validator.py # 6-rule scoring engine
```

---

## ☁️ Deployment (Render)


## 📜 Error Codes

| Code | Meaning |
|:----:|---------|
| `200` | Success — validation result returned |
| `400` | Bad request — no file, empty filename, or wrong file type |
| `401` | Unauthorized — missing API key |
| `403` | Forbidden — invalid API key |
| `404` | Endpoint not found |
| `405` | Method not allowed |
| `413` | File too large (>5 MB) |
| `500` | Internal server error |

