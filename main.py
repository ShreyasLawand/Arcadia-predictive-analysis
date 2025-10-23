from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import io

app = FastAPI(title="Harness Validation API")

# Allow frontend to access backend (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/validate")
async def validate_harness(file: UploadFile = File(...)):
    contents = await file.read()
    df = pd.read_csv(io.BytesIO(contents))

    issues = []
    summary = {"total_wires": len(df), "violations": 0}

    for _, row in df.iterrows():
        if row["Wire_Length"] > 300:
            issues.append(f"❌ Wire between {row['Component_A']} and {row['Component_B']} exceeds 300 units.")
        if row["Voltage_Rating"] not in [12, 24]:
            issues.append(f"⚠️ Unexpected voltage rating on wire between {row['Component_A']} and {row['Component_B']}.")

    summary["violations"] = len(issues)
    return {"issues": issues, "summary": summary}
