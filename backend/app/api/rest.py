from fastapi import APIRouter, HTTPException
from app.models.document import DocumentCreate, DocumentResponse
from app.services.document import DocumentService

router = APIRouter()

@router.post("/", response_model=dict)
async def create_new_document(doc_in: DocumentCreate):
    """
    Creates a new document in Object Storage and returns the document ID.
    """
    try:
        doc_id = await DocumentService.create_document(doc_in)
        return {"documentid": doc_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{document_id}", response_model=dict)
async def get_document(document_id: str):
    """
    Fetches the base document from Object Storage, applies any pending edits 
    from the Cassandra DB, and returns the current state.
    """
    try:
        content = await DocumentService.get_full_document(document_id)
        if content is None:
            raise HTTPException(status_code=404, detail="Document not found")
        
        return {
            "documentid": document_id,
            "content": content
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))