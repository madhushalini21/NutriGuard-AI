from fastapi import APIRouter, UploadFile, File
from app.services.upload_service import UploadService

router = APIRouter(
    prefix="/food",
    tags=["Food"]
)


@router.get("/ping")
def ping():
    return {
        "message": "Food API Working"
    }


@router.post("/upload")
async def upload_food_image(file: UploadFile = File(...)):

    saved_path = UploadService.save_image(file)

    return {

        "filename": file.filename,

        "content_type": file.content_type,

        "saved_path": saved_path,

        "message": "Image uploaded successfully"

    }