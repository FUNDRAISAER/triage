from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from triage import triage, init_db, save_to_db

app = FastAPI(title="Triage API")

init_db()

class TriageRequest(BaseModel):
    message: str

@app.get("/")
def home():
    return {"status": "ok", "docs": "/docs"}

@app.post("/triage")
def triage_endpoint(request: TriageRequest):
    try:
        result = triage(request.message)
    except ValueError:
        raise HTTPException(status_code=502, details="AI returned an invalid response")
    save_to_db(request.message, result)
    return result