from fastapi import APIRouter, HTTPException, UploadFile

from app.services.resume_analysis import MAX_FILE_BYTES, extract_text

router = APIRouter()


@router.post("/resumes/extract")
def extract_resume_file(file: UploadFile) -> dict[str, str]:
    """Extract text from a single TXT, PDF or DOCX file, up to 2 MiB."""
    content = file.file.read(MAX_FILE_BYTES + 1)
    if len(content) > MAX_FILE_BYTES:
        raise HTTPException(413, "Choose a file up to 2 MB or paste your résumé.")
    try:
        return {"text": extract_text(file.filename or "", content)}
    except ValueError as error:
        raise HTTPException(422, str(error)) from None
