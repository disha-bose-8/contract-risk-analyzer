from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel
from transformers import DistilBertTokenizerFast, DistilBertForSequenceClassification
from typing import List
import torch
import pdfplumber

app = FastAPI()

# =========================
# Load Model
# =========================

MODEL_PATH = "./contract_model"

tokenizer = DistilBertTokenizerFast.from_pretrained(MODEL_PATH)
model = DistilBertForSequenceClassification.from_pretrained(MODEL_PATH)
model.eval()

# =========================
# Label Mapping
# IMPORTANT: Order must match training
# =========================

label_names = [
    "Auto-Renewal",
    "Liability",
    "Neutral",
    "Penalty",
    "Termination"
]

# =========================
# Risk Weights
# =========================

RISK_WEIGHTS = {
    "Penalty": 3,
    "Termination": 2,
    "Liability": 1,
    "Auto-Renewal": 1,
    "Neutral": 0
}

# =========================
# Risk Keywords (Explainability)
# =========================

RISK_KEYWORDS = {
    "Penalty": ["penalty", "fine", "late fee", "interest", "forfeit", "liquidated damages"],
    "Termination": ["terminate", "termination", "cancel", "breach", "notice period"],
    "Liability": ["liable", "liability", "damages", "indemnify", "responsible"],
    "Auto-Renewal": ["renew", "automatic renewal", "auto-renew", "extend"],
}

# =========================
# Request Models
# =========================

class ClauseRequest(BaseModel):
    text: str

class BatchRequest(BaseModel):
    clauses: List[str]

# =========================
# Utility: Predict Single Clause
# =========================

def predict_clause(text: str):

    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        padding=True
    )

    with torch.no_grad():
        outputs = model(**inputs)
        probs = torch.softmax(outputs.logits, dim=1)

    pred_id = torch.argmax(probs, dim=1).item()
    label = label_names[pred_id]
    confidence = float(probs[0][pred_id])

    # Keyword explainability
    matched_keywords = []
    for word in RISK_KEYWORDS.get(label, []):
        if word.lower() in text.lower():
            matched_keywords.append(word)

    risk_score = RISK_WEIGHTS[label]

    return {
        "clause": text,
        "label": label,
        "confidence": confidence,
        "matched_keywords": matched_keywords,
        "risk_score": risk_score
    }

# =========================
# Single Clause Endpoint
# =========================

@app.post("/classify")
def classify_clause(request: ClauseRequest):

    result = predict_clause(request.text)

    return {
        "label": result["label"],
        "confidence": result["confidence"],
        "matched_keywords": result["matched_keywords"]
    }

# =========================
# Batch Endpoint
# =========================

@app.post("/classify-batch")
def classify_batch(request: BatchRequest):

    results = []
    total_risk_score = 0

    for clause in request.clauses:
        result = predict_clause(clause)
        total_risk_score += result["risk_score"]
        results.append(result)

    # Risk Level Logic
    if total_risk_score > 20:
        risk_level = "High"
    elif total_risk_score > 10:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    return {
        "total_risk_score": total_risk_score,
        "risk_level": risk_level,
        "clauses": results
    }

# =========================
# PDF Upload Endpoint
# =========================

@app.post("/analyze-contract")
async def analyze_contract(file: UploadFile = File(...)):

    full_text = ""

    with pdfplumber.open(file.file) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                full_text += text + "\n"

    # Simple clause split (can improve later)
    clauses = full_text.split("\n\n")

    results = []
    total_risk_score = 0

    for clause in clauses:
        clause = clause.strip()
        if not clause:
            continue

        result = predict_clause(clause)
        total_risk_score += result["risk_score"]
        results.append(result)

    # Risk Level
    if total_risk_score > 20:
        risk_level = "High"
    elif total_risk_score > 10:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    return {
        "total_risk_score": total_risk_score,
        "risk_level": risk_level,
        "total_clauses": len(results),
        "clauses": results
    }