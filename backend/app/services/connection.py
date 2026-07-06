import asyncio
from typing import Dict, List
from fastapi import WebSocket
import redis.asyncio as redis
from app.core.config import settings

class ConnectionManager:
    def __init__(self):
        self.local_rooms: Dict[str, List[WebSocket]] = {}
        # Keep track of our background listening tasks so we can cancel them
        self.room_tasks: Dict[str, asyncio.Task] = {} 
        self.redis = redis.from_url(settings.REDIS_URL, decode_responses=False)

    async def connect(self, websocket: WebSocket, document_id: str):
        await websocket.accept()
        
        # If this is the first person in the room, start a dedicated Redis listener
        if document_id not in self.local_rooms:
            self.local_rooms[document_id] = []
            task = asyncio.create_task(self._listen_to_redis(document_id))
            self.room_tasks[document_id] = task
            
        self.local_rooms[document_id].append(websocket)

    def disconnect(self, websocket: WebSocket, document_id: str):
        if document_id in self.local_rooms and websocket in self.local_rooms[document_id]:
            self.local_rooms[document_id].remove(websocket)
            
            # If the room is empty, clean up memory and kill the background task
            if not self.local_rooms[document_id]:
                del self.local_rooms[document_id]
                if document_id in self.room_tasks:
                    self.room_tasks[document_id].cancel()
                    del self.room_tasks[document_id]

    async def broadcast(self, message: bytes, document_id: str):
        # Publish the raw binary payload to Redis
        await self.redis.publish(f"doc:{document_id}", message)

    async def _listen_to_redis(self, document_id: str):
        # 1. Grab a DEDICATED connection from the pool just for this room
        pubsub = self.redis.pubsub()
        await pubsub.subscribe(f"doc:{document_id}")
        
        try:
            async for message in pubsub.listen():
                if message["type"] == "message":
                    data = message["data"] # Raw binary data
                    for connection in self.local_rooms.get(document_id, []):
                        try:
                            await connection.send_bytes(data)
                        except Exception:
                            pass
        except asyncio.CancelledError:
            # 2. When the room empties, gracefully unsubscribe and close this connection
            await pubsub.unsubscribe(f"doc:{document_id}")
            await pubsub.close()

manager = ConnectionManager()