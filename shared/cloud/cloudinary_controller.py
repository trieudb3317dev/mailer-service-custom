# Cloudinary Controller
import logging
from fastapi import APIRouter, File, HTTPException, Request, UploadFile
from .cloudinary_service import CloudinaryService

router = APIRouter(prefix="/api/v1", tags=["Cloudinary"])
cloudinary_service = CloudinaryService()


@router.get("/cloudinary/test")
def test_cloudinary(request: Request):
    """Test endpoint to verify Cloudinary integration."""
    return {"message": "Cloudinary integration is working!"}


@router.post("/cloudinary/upload/file")
def upload_avatar(
    request: Request,
    file: UploadFile = File(alias="file"),
):
    """Upload an avatar image for the currently authenticated user."""

    if not file or not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")

    # Pass the UploadFile object directly; cloudinary_service.upload_image understands UploadFile
    result = cloudinary_service.upload_image(file)

    # return result
    if not result.get("url"):
        raise HTTPException(status_code=500, detail="Failed to upload avatar")

    # Update user's avatar_url in the database
    # return user_service.upload_avatar(db, userId, result.get("url"))
    return {"message": "Avatar uploaded successfully", "url": result.get("url")}
