from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import time
from backend.predictor import predict_url
from backend.reputation import analyze_domain
from backend.risk_assessor import assess_risk
from backend.domain_analyzer import(analyze_domain_lookalikes, load_tranco_domains)


app = FastAPI(title = "PhishGuard API")
tranco_domains = load_tranco_domains()

class URLRequest(BaseModel):
    url: str

@app.get("/health")
def health_check():
    return {"status" : "ok"}

@app.post("/predict")
def predict(request : URLRequest):
    start = time.time()
    try:
        result = predict_url(request.url)
        print("Prediction:", time.time() - start)
        domain_info = analyze_domain(request.url)
        print("Reputation:", time.time() - start)
        lookalike_info = analyze_domain_lookalikes(request.url, tranco_domains)
        print("Lookalikes:", time.time() - start)
        domain_info["lookalike_analysis"] = lookalike_info
        result["domain_intelligence"] = domain_info
        risk_assessment = assess_risk(result, domain_info)
        print("Risk assessment:", time.time() - start)
        result["risk_assessment"]  = risk_assessment
        return result

    except ValueError as e:
        raise HTTPException(status_code= 400, detail= str(e))