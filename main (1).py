import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from database import init_db, seed_assets
from routers import router
from engine import simulation_step
from ws_manager import manager

app = FastAPI(title="JeevanSetu AI - Backend (Team 3)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],
)

app.include_router(router)

@app.on_event("startup")
async def startup():
    init_db()
    seed_assets()
    asyncio.create_task(simulation_loop())

async def simulation_loop():
    """Phase 5/6: moves assets toward assigned survivors every 2s and broadcasts updates."""
    while True:
        await asyncio.sleep(2)
        events = simulation_step()
        for e in events:
            await manager.broadcast(e)

@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    await manager.connect(ws)
    try:
        while True:
            await ws.receive_text()  # keep-alive; client can send pings
    except WebSocketDisconnect:
        manager.disconnect(ws)

@app.get("/")
def root():
    return {"status": "JeevanSetu AI backend running", "docs": "/docs"}
