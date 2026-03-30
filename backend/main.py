from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
import logging

from app.routes.generate import router as generate_router
from app.routes.detect import router as detect_router
from app.routes.feedback import router as feedback_router
from app.routes.resize import router as resize_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

app = FastAPI(
    title="AdZap API",
    description="AI-powered advertisement generator using YOLO, BLIP, and Gemini.",
    version="1.0.0",
)

# CORS — allow React dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve generated images statically
OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)
app.mount("/output", StaticFiles(directory=OUTPUT_DIR), name="output")

# Include routers
app.include_router(generate_router, tags=["Generate"])
app.include_router(detect_router, tags=["Detect"])
app.include_router(feedback_router, tags=["Feedback"])
app.include_router(resize_router, tags=["Resize"])


@app.get("/")
async def root():
    return {"status": "ok", "message": "AdZap API is running. Visit /docs for Swagger UI."}


@app.get("/health")
async def health():
    return {"status": "healthy"}
