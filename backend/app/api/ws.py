from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.services.connection import manager

router = APIRouter()

@router.websocket("/{document_id}")
async def document_collaboration(websocket: WebSocket, document_id: str):
    await manager.connect(websocket, document_id)
    try:
        while True:
            # 1. Receive raw binary data (bytes) from Yjs
            data = await websocket.receive_bytes()
            
            # 2. Broadcast the raw bytes directly
            await manager.broadcast(data, document_id)
    except WebSocketDisconnect:
        manager.disconnect(websocket, document_id)