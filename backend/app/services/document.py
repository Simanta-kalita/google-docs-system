import uuid
import logging
from datetime import datetime
import pycrdt  # Requires: pip install pycrdt

from app.repositories.s3_repo import s3_repo
from app.repositories.cql_repo import cql_repo
from app.models.document import DocumentCreate, DocumentResponse

logger = logging.getLogger(__name__)

class DocumentService:
    
    @staticmethod
    async def create_document(doc_in: DocumentCreate) -> str:
        doc_id = str(uuid.uuid4())
        
        # Save initial state to S3
        # Assuming doc_in.content is the initial binary Yjs state from the client
        await s3_repo.save_document(doc_id, doc_in.content)
        return doc_id

    @staticmethod
    async def get_full_document(document_id: str) -> bytes:
        """
        Fetches the base document from S3, then fetches any pending
        edits from Cassandra and applies them using Y-CRDT to get the current state.
        """
        # 1. Get base blob from Object Storage (expected to be bytes)
        base_content = await s3_repo.get_document(document_id)
        if base_content is None:
            raise ValueError(f"Document with ID {document_id} not found.")

        # 2. Get uncompacted edits from Cassandra
        pending_edits = await cql_repo.get_edits(document_id)

        # 3. Apply exact Yjs edits to the base CRDT state
        ydoc = pycrdt.Doc()
        
        # Load the base state into the document
        if base_content:
            ydoc.apply_update(base_content)
            
        # Apply all pending binary updates exactly as they were recorded
        for edit in pending_edits:
            # Assumes edit.data contains the raw binary Yjs update (bytes)
            ydoc.apply_update(edit.data)
            
        # Return the fully merged binary state to the caller/client
        return ydoc.get_update()

    @staticmethod
    async def trigger_compaction(document_id: str) -> None:
        """
        Simulates pushing a task to a Message Queue (Kafka) 
        so a worker can merge Cassandra edits into S3.
        """
        logger.info(f"[Queue] Task queued: Compact document {document_id}")
        # MessageQueue.publish("compaction_topic", {"doc_id": document_id})

    @staticmethod
    async def add_edit(document_id: str, edit_content: bytes) -> None:
        """
        Appends a new binary edit/delta to Cassandra.
        """
        edit_id = str(uuid.uuid4())
        timestamp = datetime.utcnow()
        
        # Save binary delta to Cassandra for fast write performance
        await cql_repo.save_edit(document_id, edit_id, edit_content, timestamp)