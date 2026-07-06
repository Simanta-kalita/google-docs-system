from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import uuid

class DocumentBase(BaseModel):
    title: str = Field(default="Untitled Document", max_length=255)

class DocumentCreate(DocumentBase):
    content: Optional[str] = ""

class DocumentResponse(DocumentBase):
    id: str
    content: str
    created_at: datetime
    updated_at: datetime

class EditPayload(BaseModel):
    user_id: str
    delta: dict # Represents the OT/CRDT change
    timestamp: datetime = Field(default_factory=datetime.utcnow)