from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from pydantic import BaseModel

# ---------------- Import models and DB session ----------------
from app.models.database import get_db
from app.models.job_description import JobDescription
from app.models.user import User
from app.auth import get_current_user  # Authentication dependency

router = APIRouter(prefix="/job-description", tags=["Job Description"])

# ---------------- Schemas ----------------
class JobDescriptionCreate(BaseModel):
    """
    Schema for creating or updating a Job Description.
    The authenticated user's ID is inferred from the token.
    """
    description: str


class JobDescriptionResponse(BaseModel):
    """
    Response schema for Job Description.
    Converts SQLAlchemy model attributes into Pydantic model.
    """
    id: int
    description: str
    created_by: int
    created_at: datetime
    updated_at: datetime

    # Pydantic v2 fix
    model_config = {"from_attributes": True}


class StandardResponse(BaseModel):
    """
    Standardized API response wrapper.
    """
    status: str  # 'success' or 'error'
    message: str
    data: dict | list | None = None


# ---------------- Routes ----------------
@router.post("/", response_model=StandardResponse, status_code=status.HTTP_201_CREATED)
def create_job_description(
    payload: JobDescriptionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new Job Description.
    Only authenticated users can create.
    """
    jd = JobDescription(
        description=payload.description,
        created_by=current_user.id,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )

    db.add(jd)
    db.commit()
    db.refresh(jd)

    # Convert SQLAlchemy model -> Pydantic model
    jd_response = JobDescriptionResponse.from_orm(jd)

    return StandardResponse(
        status="success",
        message="Job Description created successfully",
        data={"job_description": jd_response}
    )


@router.get("/", response_model=StandardResponse)
def get_all_job_descriptions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retrieve all Job Descriptions created by the authenticated user.
    """
    jds = db.query(JobDescription).filter(JobDescription.created_by == current_user.id).all()

    # Convert list of SQLAlchemy models -> list of Pydantic models
    jd_list = [JobDescriptionResponse.from_orm(jd) for jd in jds]

    return StandardResponse(
        status="success",
        message=f"{len(jd_list)} job description(s) retrieved successfully",
        data={"job_descriptions": jd_list}
    )


@router.get("/{jd_id}", response_model=StandardResponse)
def get_job_description(
    jd_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retrieve a single Job Description by ID.
    Only the creator can access it.
    """
    jd = db.query(JobDescription).filter(
        JobDescription.id == jd_id,
        JobDescription.created_by == current_user.id
    ).first()

    if not jd:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job Description not found"
        )

    jd_response = JobDescriptionResponse.from_orm(jd)

    return StandardResponse(
        status="success",
        message="Job Description retrieved successfully",
        data={"job_description": jd_response}
    )


@router.put("/{jd_id}", response_model=StandardResponse)
def update_job_description(
    jd_id: int,
    payload: JobDescriptionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update a Job Description completely.
    Only the creator can update.
    """
    jd = db.query(JobDescription).filter(
        JobDescription.id == jd_id,
        JobDescription.created_by == current_user.id
    ).first()

    if not jd:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job Description not found"
        )

    # Update fields
    jd.description = payload.description
    jd.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(jd)

    jd_response = JobDescriptionResponse.from_orm(jd)

    return StandardResponse(
        status="success",
        message="Job Description updated successfully",
        data={"job_description": jd_response}
    )


@router.delete("/{jd_id}", response_model=StandardResponse)
def delete_job_description(
    jd_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a Job Description permanently.
    Only the creator can delete.
    """
    jd = db.query(JobDescription).filter(
        JobDescription.id == jd_id,
        JobDescription.created_by == current_user.id
    ).first()

    if not jd:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job Description not found"
        )

    db.delete(jd)
    db.commit()

    return StandardResponse(
        status="success",
        message="Job Description deleted successfully",
        data=None
    )
