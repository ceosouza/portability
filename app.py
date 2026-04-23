from pathlib import Path
from fastapi import FastAPI, UploadFile, File
from fastapi.staticfiles import StaticFiles
import csv
from io import StringIO

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI()
cases = []

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.post("/api/upload")
async def upload(file: UploadFile = File(...)):
    global cases
    content = await file.read()
    reader = csv.DictReader(StringIO(content.decode("utf-8")))
    cases = []
    for i, row in enumerate(reader):
        cases.append({
            "id": i,
            "code": row.get("abr_code"),
            "reason": row.get("reason"),
            "status": "REJECTED"
        })
    return {"cases": len(cases)}

@app.get("/api/cases")
def get_cases():
    return cases

@app.post("/api/recover")
def recover():
    for c in cases:
        if c["code"] in ["202", "401", "303"]:
            c["status"] = "APPROVED"
        else:
            c["status"] = "HUMAN"
    return {"done": True}

app.mount("/", StaticFiles(directory=str(STATIC_DIR), html=True), name="static")
