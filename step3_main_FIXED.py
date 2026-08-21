
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import pickle
import numpy as np
import os

# Create static folder if it doesn't exist
os.makedirs("static", exist_ok=True)

# Create the API app
app = FastAPI(title="Beverage Health Score API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load model
print("Loading model...")
with open("model.pkl", "rb") as f:
    model = pickle.load(f)
with open("scaler.pkl", "rb") as f:
    scaler = pickle.load(f)
with open("feature_cols.pkl", "rb") as f:
    feature_cols = pickle.load(f)
print("Model loaded successfully!")

grade_names = {0: "A (Excellent)", 1: "B (Good)", 2: "C (Average)", 3: "D (Poor)", 4: "E (Bad)"}
grade_colors = {0: "#2e7d32", 1: "#689f38", 2: "#f9a825", 3: "#ef6c00", 4: "#c62828"}

class BeverageInput(BaseModel):
    energy_100g: float
    fat_100g: float = 0
    saturated_fat_100g: float = 0
    carbohydrates_100g: float = 0
    sugars_100g: float
    fiber_100g: float = 0
    proteins_100g: float = 0
    salt_100g: float = 0
    fruits_veg_100g: float = 0
    alcohol_100g: float = 0
    caffeine_100g: float = 0

@app.post("/predict")
def predict(data: BeverageInput):
    features = np.array([[
        data.energy_100g, data.fat_100g, data.saturated_fat_100g,
        data.carbohydrates_100g, data.sugars_100g, data.fiber_100g,
        data.proteins_100g, data.salt_100g, data.fruits_veg_100g,
        data.alcohol_100g, data.caffeine_100g
    ]])
    features_scaled = scaler.transform(features)
    pred = int(model.predict(features_scaled)[0])
    prob = model.predict_proba(features_scaled)[0]
    confidence = float(max(prob))
    return {
        "grade": grade_names[pred],
        "grade_code": pred,
        "color": grade_colors[pred],
        "confidence": round(confidence, 3),
        "probabilities": {grade_names[i]: round(v, 3) for i, v in enumerate(prob)}
    }

@app.post("/reformulate")
def reformulate(data: BeverageInput):
    suggestions = []
    if data.sugars_100g > 10: suggestions.append("Reduce sugar by 30% -> Better grade")
    if data.salt_100g > 0.1: suggestions.append("Reduce salt by 50% -> Better grade")
    if data.fruits_veg_100g < 10: suggestions.append("Add 15% real fruit juice -> Better grade")
    if data.fiber_100g < 1: suggestions.append("Add fiber (1-2g) -> Better grade")
    if data.saturated_fat_100g > 1: suggestions.append("Reduce saturated fat -> Better grade")
    if data.energy_100g > 250: suggestions.append("Reduce calories -> Better grade")
    if not suggestions: suggestions.append("Great formulation! Minor tweaks possible.")
    return {"suggestions": suggestions}

@app.get("/")
def home():
    return {"message": "Beverage Health Score API is running!", "status": "OK"}

# Serve UI files
app.mount("/", StaticFiles(directory="static", html=True))
