from fastapi import APIRouter, HTTPException, status


router = APIRouter(prefix="/api/v1/rag", tags=["RAG Routes"])


@router.post("/upload-file")
def upload_file():
    """Endpoint for uploading files"""
    
    return "Endpoint for uploading file"



@router.post("/simple-rag")
def simple_rag():
    """Endpoint for accessing simple RAG system"""
    
    return "Endpoint for accessing simple RAG system"


@router.post("/agentic-rag")
def agentic_rag():
    """Endpoint for accessing agentic RAG system"""

    return "Endpoint for accessing agentic RAG system"