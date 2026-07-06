from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import ws, rest # <-- Imported rest here

app = FastAPI(title="Google Docs Clone API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Register Routers ---
app.include_router(rest.router, prefix="/api/documents", tags=["REST API"]) # <-- Added this
app.include_router(ws.router, prefix="/ws", tags=["WebSockets"])

@app.get("/api/health")
async def health_check():
    return {"status": "healthy"}