from fastapi import FastAPI
import uvicorn
from src.api.player_router import router

app = FastAPI(title="Player Service - Breakthrough Agent")
app.include_router(router)

@app.get("/")
def read_root():
    return {"message": "Welcome to Player Service"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8002, reload=True)
