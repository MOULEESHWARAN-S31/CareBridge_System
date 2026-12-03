"""CareBridge intent service. Put carebridge_intent.joblib in the same folder."""
from pathlib import Path

import joblib
from fastapi import FastAPI
from pydantic import BaseModel, Field

# Only load model files you trained yourself: a .joblib file can run code.
bundle = joblib.load(Path(__file__).with_name("carebridge_intent.joblib"))
model = bundle["model"]
THRESHOLD = 0.35

app = FastAPI(title="CareBridge Intent Service")


class Query(BaseModel):
    message: str = Field(min_length=1, max_length=500)


@app.post("/predict")
def predict(query: Query):
    probs = model.predict_proba([query.message.lower().strip()])[0]
    best = probs.argmax()
    confidence = float(probs[best])
    intent = str(model.classes_[best]) if confidence >= THRESHOLD else "unknown"
    return {"intent": intent, "confidence": round(confidence, 2)}