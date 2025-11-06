from fastapi import FastAPI
from app.routes import home, candidates, jd_upload, process_candidate, export_excel
from dotenv import load_dotenv
import os

load_dotenv()

app = FastAPI(title="Candidate Verification System")

# Include routers
app.include_router(home.router)
app.include_router(candidates.router)
app.include_router(jd_upload.router)
app.include_router(process_candidate.router)
app.include_router(export_excel.router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
