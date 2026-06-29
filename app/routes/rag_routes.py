from fastapi import APIRouter, HTTPException, status

import logging
import uuid
import os


from fastapi import UploadFile, File, Header
from app.services.file_upload_service import check_file_size, get_upload_directory
from app.services.file_upload_service import is_allowed_mime_type, get_file_extension,upload_file_in_directory 
import app.services.rag_service as rag_service
import magic

import shutil

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/rag", tags=["RAG Routes"])


@router.get("/trigger")
async def trigger():
    """
    Triggers the RAG pipelline build
    """

    return await rag_service.process_files()



@router.post("/upload-file")
async def upload_file(
    file: UploadFile = File(...),
    content_length: int = Header(None, alias="Content-Length")
    ):
    """Endpoint for uploading files"""
    logger.info(f"UPLOAD FILE - File name {file.filename} , File size is {content_length}")

    #secure_filename, path = upload_file_in_directory(file, content_length)
    if not check_file_size(content_length=content_length):
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, 
            detail="File size exceeds the limit."
        )

    # analyzing the file signature
    first_chunk = await file.read(2048)
    mime = magic.Magic(mime=True)
    actual_mime_type = mime.from_buffer(first_chunk)
    logger.info(f"File signature : {actual_mime_type}")

    if not is_allowed_mime_type(actual_mime_type=actual_mime_type):
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, 
            detail=f"Unsupported file type: {actual_mime_type}."
        )

    # Reset the file pointer back to the beginning
    await file.seek(0)

    # Secure filename generation 
    file_extension = get_file_extension(actual_mime_type)
    secure_filename = f"{uuid.uuid4()}{file_extension}"

    file_path = os.path.join(get_upload_directory(), secure_filename)

    logger.info(f"Uploading the file -> Actual Name : {file.filename} , Uploaded Name : {secure_filename}")
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {
        "message": "File uploaded successfully",
        "uploaded_filename": secure_filename,
        "filename": file.filename,
        "path": str(file_path)
    }
    



@router.post("/simple-rag")
def simple_rag():
    """Endpoint for accessing simple RAG system"""
    
    return "Endpoint for accessing simple RAG system"


@router.post("/agentic-rag")
def agentic_rag():
    """Endpoint for accessing agentic RAG system"""

    return "Endpoint for accessing agentic RAG system"