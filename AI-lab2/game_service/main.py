from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
import uvicorn
import os
from src.api.routes import router

app = FastAPI(title="Game Service - Breakthrough")
app.include_router(router)

os.makedirs("static", exist_ok=True)
app.mount("/", StaticFiles(directory="static", html=True), name="static")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)

