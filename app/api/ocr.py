from fastapi import APIRouter, UploadFile, File
import os
import shutil

from app.ocr.easy_ocr import extract_text
from app.llm.gemini_parser import extract_food_information

router = APIRouter(
    prefix="/ocr",
    tags=["OCR"]
)

UPLOAD_FOLDER = "uploads"


@router.post("/extract")
async def ocr_extract(file: UploadFile = File(...)):

    # Create uploads folder if it doesn't exist
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

    # Save uploaded image
    image_path = os.path.join(UPLOAD_FOLDER, file.filename)

    with open(image_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Extract text using EasyOCR
    ocr_text = extract_text(image_path)

    # Print OCR output in terminal (optional, for debugging)
    print("\n========== OCR OUTPUT ==========\n")
    for line in ocr_text:
        print(line)
    print("\n===============================\n")

    # Send OCR text to Gemini
    gemini_result = extract_food_information("\n".join(ocr_text))

    # Return response
    return {
        "success": True,
        "filename": file.filename,
        "ocr_text": ocr_text,
        "gemini_output": gemini_result
    }