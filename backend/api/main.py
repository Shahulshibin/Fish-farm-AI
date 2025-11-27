from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
import csv
from datetime import datetime

from backend.ml.regression_model import predict_growth, train_growth_model
from backend.ml.optimizer import optimize_feed
from backend.ml.disease_risk_model import predict_disease_risk
from backend.utils.helpers import estimate_harvest_date, cost_per_kg, stock_tracker

app = FastAPI()

# Enable CORS so the HTML frontend (file:// or different port) can call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For production, restrict this to your actual frontend origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------- Models -----------------

class GrowthInput(BaseModel):
    temperature: float
    ph: float
    food_amount: float


class OptimizeInput(BaseModel):
    current_weight: float
    target_weight: float
    days_left: int


class DiseaseInput(BaseModel):
    temp: float
    ph: float
    ammonia: float


class HarvestInput(BaseModel):
    current_weight: float
    target_weight: float
    daily_growth: float


class CostInput(BaseModel):
    feed_price: float          # price per kg
    food_amount: float         # grams fed
    growth: float              # grams gained


class StockInput(BaseModel):
    current_stock: float       # kg
    used_today: float          # kg


class WaterLogAdd(BaseModel):
    pond_name: str
    species: str
    temperature: float
    ph: float
    ammonia: float
    notes: Optional[str] = ""


class WaterLogEntry(BaseModel):
    timestamp: str
    pond_name: str
    species: str
    temperature: float
    ph: float
    ammonia: float
    notes: str


# CSV file for water log
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
WATER_LOG_PATH = os.path.join(DATA_DIR, "water_log.csv")
os.makedirs(DATA_DIR, exist_ok=True)


def _ensure_water_log_header():
    if not os.path.exists(WATER_LOG_PATH):
        with open(WATER_LOG_PATH, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["timestamp", "pond_name", "species", "temperature", "ph", "ammonia", "notes"])


# --------------- Basic routes -----------------


@app.get("/")
def home():
    return {"status": "FishFarm AI Backend Running"}


@app.post("/train")
def train():
    return {"message": train_growth_model()}


# --------------- AI / ML core -----------------


@app.post("/predict_growth")
def predict(input: GrowthInput):
    result = predict_growth(input.temperature, input.ph, input.food_amount)
    return {"predicted_growth_rate": result}


@app.post("/optimize_feed")
def optimize(input: OptimizeInput):
    feed = optimize_feed(input.current_weight, input.target_weight, input.days_left)
    return {"feed_for_today": feed}


@app.post("/disease_risk")
def disease(input: DiseaseInput):
    return predict_disease_risk(input.temp, input.ph, input.ammonia)


# --------------- Extra features -----------------


@app.post("/estimate_harvest_date")
def harvest(input: HarvestInput):
    days_needed = estimate_harvest_date(
        input.current_weight, input.target_weight, input.daily_growth
    )
    return {"days_needed": days_needed}


@app.post("/cost_per_kg")
def cost(input: CostInput):
    cost_value = cost_per_kg(input.feed_price, input.food_amount, input.growth)
    return {"cost_per_kg": cost_value}


@app.post("/stock_tracker")
def stock(input: StockInput):
    remaining = stock_tracker(input.current_stock, input.used_today)
    return {"remaining_stock": remaining}


# --------------- Water quality log -----------------


@app.post("/water_log/add")
def add_water_log(entry: WaterLogAdd):
    """Save a new water quality record to CSV."""
    _ensure_water_log_header()
    timestamp = datetime.now().isoformat(timespec="seconds")
    with open(WATER_LOG_PATH, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            timestamp,
            entry.pond_name,
            entry.species,
            entry.temperature,
            entry.ph,
            entry.ammonia,
            entry.notes or "",
        ])
    return {"message": "Water log added successfully", "timestamp": timestamp}


@app.get("/water_log/list", response_model=List[WaterLogEntry])
def list_water_logs(limit: int = 20):
    """Return last `limit` water quality rows."""
    _ensure_water_log_header()
    rows: List[WaterLogEntry] = []
    if not os.path.exists(WATER_LOG_PATH):
        return rows

    with open(WATER_LOG_PATH, mode="r", newline="", encoding="utf-8") as f:
        reader = list(csv.DictReader(f))

    # get last `limit` entries
    for row in reader[-limit:]:
        rows.append(
            WaterLogEntry(
                timestamp=row["timestamp"],
                pond_name=row["pond_name"],
                species=row["species"],
                temperature=float(row["temperature"]),
                ph=float(row["ph"]),
                ammonia=float(row["ammonia"]),
                notes=row.get("notes", ""),
            )
        )
    return rows
