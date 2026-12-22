from fastapi import FastAPI

from utils.risk import assess_risk

from .schemas import RiskRequest, RiskResponse

app = FastAPI(
    title="Flood Early-Warning Prototype API",
    description=(
        "Prototype API for the flood early-warning demo. "
        "It evaluates readings sent by the caller; it has no live data feed."
    ),
    version="2.0.0",
)


@app.get("/")
def root():
    return {
        "name": "Flood Early-Warning Prototype API",
        "status": "operational",
        "endpoints": ["/health", "/risk"],
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/risk", response_model=RiskResponse)
def risk(request: RiskRequest):
    level = assess_risk(request.distances_cm, request.threshold)
    return RiskResponse(level=level, threshold=request.threshold)
