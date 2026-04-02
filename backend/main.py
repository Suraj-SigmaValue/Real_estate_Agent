from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
import sys
import os
from dotenv import load_dotenv

# Load environment variables
# Load environment variables
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.agent.react_agent import RealEstateAgent

app = FastAPI(title="Real Estate Intelligence Agent API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

agent = RealEstateAgent()

@app.get("/ask_stream")
async def ask_stream(question: str):
    """
    Streams the agent's execution trace and final markdown report
    back to the frontend using Server-Sent Events (SSE).
    """
    return StreamingResponse(agent.execute_stream(question), media_type="text/event-stream")

@app.get("/health")
def health_check():
    return {"status": "Agent API is live with 18 tools across DB1, DB2, DB3, DB4."}

@app.get("/")
def read_root():
    return {"message": "Real Estate Intelligence Agent API. Use /ask_stream?question=... or open the frontend."}

# Serve the frontend static directory
frontend_dir = os.path.join(os.path.dirname(__file__), '..', 'frontend')
if os.path.isdir(frontend_dir):
    app.mount("/ui", StaticFiles(directory=frontend_dir, html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
