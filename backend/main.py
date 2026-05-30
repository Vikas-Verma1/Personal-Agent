import os
import uvicorn

if __name__ == "__main__":
    # Read the port assigned by the cloud platform, default to 8000 locally
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port)
    
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import auth
import agent

app = FastAPI(title="Personal Agent - Engine Core Hub")

# Cross-origin controls allowing secure development hooks
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(agent.router)

@app.get("/")
def read_root():
    return {"status": "Active", "engine": "FastAPI Agent Core Server"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)