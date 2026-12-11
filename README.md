Live demo:  https://fake-job-detector-n5ae.onrender.com
---
title: Fake Job Posting Detector
emoji: 🔍
colorFrom: blue
colorTo: gray
sdk: docker
app_port: 7860
pinned: false
---

# Fake Job Posting Detector

A small web app that checks whether a job posting looks genuine or fraudulent.
A scikit-learn model trained on the Kaggle
[Real or Fake: Fake Job Posting Prediction](https://www.kaggle.com/datasets/shivamb/real-or-fake-fake-jobposting-prediction)
dataset is served with FastAPI, and a single-file HTML/CSS/JS page is the interface.

## How it works

1. The notebook combines `title`, `company_profile`, `description` and `requirements` into one `text` column.
2. A `ColumnTransformer` processes the data:
   - text: `CountVectorizer` (English stop words, 5000 features)
   - categorical: `OneHotEncoder` (employment type, experience, education)
   - numeric: passed through (remote work, company logo, screening questions)
3. A `LogisticRegression` model (`class_weight="balanced"`) classifies the posting.
4. The pipeline is saved as `model.pkl` and loaded by `app.py`.

Test-set results (3,576 postings):

| Class | Precision | Recall | F1 |
|---|---|---|---|
| Genuine (0) | 0.99 | 0.99 | 0.99 |
| Fraudulent (1) | 0.76 | 0.87 | 0.81 |

Overall accuracy is 98%. The model is a statistical aid, not proof that a posting is fake.

## Project structure

```
project NLP/
├── P24_Project.ipynb   # training notebook
├── model.pkl           # saved pipeline (created by the notebook)
├── app.py              # FastAPI backend
├── index.html          # UI (HTML + CSS + JS in one file)
├── requirements.txt
└── README.md
```

## Setup

Requires Python 3.9 or newer.

```powershell
# 1. Create and activate a virtual environment (skip if you already have one)
python -m venv .venv
.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt
```

On macOS or Linux, activate with `source .venv/bin/activate`.

## Create the model (first time only)

Open `P24_Project.ipynb`, run all cells, and make sure the last cell creates `model.pkl`
in the project folder. The notebook downloads the dataset with `kagglehub`.

## Run the app

From the project folder:

```powershell
python -m uvicorn app:app --reload
```

Open http://127.0.0.1:8000 in your browser.

Interactive API docs are available at http://127.0.0.1:8000/docs.

## API

`POST /predict`

Request body (JSON):

```json
{
  "title": "Data Entry Clerk",
  "company_profile": "",
  "description": "Earn $5000 per week from home...",
  "requirements": "",
  "employment_type": "Unknown",
  "required_experience": "Unknown",
  "required_education": "Unknown",
  "telecommuting": 1,
  "has_company_logo": 0,
  "has_questions": 0
}
```

Response:

```json
{
  "prediction": 1,
  "fraud_probability": 0.93
}
```

`prediction` is `1` when the fraud probability is 0.5 or higher, otherwise `0`.
`description` is required; the other fields are optional.

## Troubleshooting

| Problem | Fix |
|---|---|
| `uvicorn: Got unexpected extra argument` | Run `python -m uvicorn app:app --reload` instead, or reinstall with `pip install --force-reinstall uvicorn click` |
| `FileNotFoundError: model.pkl` | Run the notebook to create it, and start the server from the folder that contains it |
| `ModuleNotFoundError` | Activate the virtual environment and run `pip install -r requirements.txt` |
| Version warning when loading the model | Install the same scikit-learn version used for training (`pip show scikit-learn` in the notebook environment) |
| "Could not reach the server" in the page | The server is not running, or you opened `index.html` directly. Open http://127.0.0.1:8000 instead |
