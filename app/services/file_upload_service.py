from pathlib import Path



# Configuration
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB limit
UPLOAD_DIR = Path("C:/Users/33shu/Documents/Coding/Agentic-RAG-System/RAG_Files/uploads")
ALLOWED_MIME_TYPES = ["application/pdf", "text/plain"]


def upload_file_in_directory():
    print("TODO : Implement this")


def check_file_size(content_length):
    if content_length and content_length > MAX_FILE_SIZE:
        return False
    return True

def get_upload_directory():
    return UPLOAD_DIR

def is_allowed_mime_type(actual_mime_type):
    if actual_mime_type not in ALLOWED_MIME_TYPES:
        return False
    return True

def get_file_extension(mime_type):
    if mime_type == "application/pdf":
        return ".pdf"
    else:
        return ".txt"