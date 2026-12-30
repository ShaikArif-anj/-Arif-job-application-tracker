"""Populate the running API with fictional sample applications and resumes."""
import csv
from pathlib import Path
import httpx
ROOT=Path(__file__).resolve().parents[1]/"test_data"
with httpx.Client(base_url="http://127.0.0.1:8002",timeout=30) as client:
    existing={j["company"] for j in client.get("/applications").raise_for_status().json()}
    count=0
    for row in csv.DictReader((ROOT/"applications.csv").open(encoding="utf-8")):
        if row["company"] in existing: continue
        filename=row.pop("resume_file")
        result=client.post("/applications",json=row).raise_for_status().json()
        with (ROOT/"resumes"/"valid"/filename).open("rb") as pdf:
            client.post(f'/applications/{result["id"]}/resume',files={"file":(filename,pdf,"application/pdf")}).raise_for_status()
        count+=1
    print(f"Added {count} sample applications. Existing company names were skipped.")
