from pathlib import Path

import joblib
from fastapi import FastAPI
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model" / "linear_model.joblib"
model = joblib.load(MODEL_PATH)

app = FastAPI(title="Estimador de precio de terrenos")


class PriceEstimateRequest(BaseModel):
    terreno_m2: float = Field(gt=0, allow_inf_nan=False)


class PriceEstimateResponse(BaseModel):
    terreno_m2: float
    precio_estimado_cop: float


def estimate_price(terreno_m2: float) -> PriceEstimateResponse:
    precio = float(model.predict([[terreno_m2]])[0])
    return PriceEstimateResponse(
        terreno_m2=terreno_m2,
        precio_estimado_cop=precio,
    )


@app.get("/predict")
def get_model() -> dict[str, str]:
    return {"modelo": type(model).__name__}


@app.post("/predict", response_model=PriceEstimateResponse)
def predict_post(request: PriceEstimateRequest) -> PriceEstimateResponse:
    return estimate_price(request.terreno_m2)