# import json
# from fastapi import APIRouter, Depends, HTTPException, status
# from sqlalchemy.orm import Session
# from typing import List
# from datetime import datetime
# from pydantic import BaseModel, EmailStr

# # ---------------- Import models and DB session ----------------
# from app.models.database import get_db
# from app.models.interviewer import Interviewer
# from app.models.user import User
# from app.auth import get_current_user  # Authentication dependency

# router = APIRouter(prefix="/interviewer", tags=["Interviewer"])

# # ---------------- Schemas ----------------
# class InterviewerCreate(BaseModel):
#     """
#     Schema for creating or updating an Interviewer.
#     """
#     name: str
#     skills: List[str]
#     experience: int
#     mobile: str
#     email: EmailStr


# class InterviewerResponse(BaseModel):
#     """
#     Response schema for Interviewer.
#     """
#     id: int
#     name: str
#     skills: List[str]
#     experience: int
#     mobile: str
#     email: str
#     created_by: int
#     created_at: datetime
#     updated_at: datetime

#     class Config:
#         from_attributes = True



# class StandardResponse(BaseModel):
#     """
#     Standardized API response wrapper.
#     """
#     status: str  # 'success' or 'error'
#     message: str
#     data: dict | list | None = None
    
#     class Config:
#         from_attributes = True


# # ---------------- Routes ----------------
# @router.post("/", response_model=StandardResponse, status_code=status.HTTP_201_CREATED)

# def create_interviewer(
#     payload: InterviewerCreate,
#     current_user: User = Depends(get_current_user),
#     db: Session = Depends(get_db)
# ):
#     try:

#         existing_mobile = db.query(Interviewer).filter(Interviewer.mobile == payload.mobile).first()
#         if existing_mobile:
#             return StandardResponse(
#                 status="error",
#                 message=f"Interviewer with mobile {payload.mobile} already exists",
#                 data={}
#             )

#         existing = db.query(Interviewer).filter(Interviewer.email == payload.email).first()
#         if existing:
#             return StandardResponse(
#                 status="error",
#                 message=f"Interviewer with email {payload.email} already exists",
#                 data={}
#             )
    
#         # Validate requisition ownership and existence
#         # This ensures users can only create job posts from their own requisitions
#         # Create job post with AI-generated content and requisition data
#         interviewer = Interviewer(
#             name=payload.name,
#             skills=payload.skills,  # convert list -> JSON string
#             experience=payload.experience,
#             mobile=payload.mobile,
#             email=payload.email,
#             created_by=current_user.id,
#             created_at=datetime.utcnow(),
#             updated_at=datetime.utcnow()
#              )
#         # Persist job post to database with transaction management
#         # This ensures data consistency and proper error handling
#         db.add(interviewer)
#         db.commit()
#         db.refresh(interviewer)
            
#         return StandardResponse(
#             status="success",
#             message="Interviewer created successfully",
#             data={"interviewers": interviewer}
#         )
            
#     except HTTPException:
#         raise
#     except Exception as e:
#         db.rollback()
#         raise HTTPException(
#             status_code=500,
#             detail=f"Failed to create job post: {str(e)}"
#         )


# def get_all_interviewers(
#     current_user: User = Depends(get_current_user),
#     db: Session = Depends(get_db)
# ):
#     """
#     Retrieve all Interviewers created by the authenticated user.
#     """
#     interviewers = db.query(Interviewer).filter(Interviewer.created_by == current_user.id).all()
#     resp_list = [InterviewerResponse.from_orm(i) for i in interviewers]

#     return StandardResponse(
#         status="success",
#         message=f"{len(resp_list)} interviewer(s) retrieved successfully",
#         data={"interviewers": resp_list}
#     )


# @router.get("/{interviewer_id}", response_model=StandardResponse)
# def get_interviewer(
#     interviewer_id: int,
#     current_user: User = Depends(get_current_user),
#     db: Session = Depends(get_db)
# ):
#     """
#     Retrieve a single Interviewer by ID.
#     Only the creator can access it.
#     """
#     interviewer = db.query(Interviewer).filter(
#         Interviewer.id == interviewer_id,
#         Interviewer.created_by == current_user.id
#     ).first()

#     if not interviewer:
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Interviewer not found")

#     resp = InterviewerResponse.from_orm(interviewer)
#     return StandardResponse(
#         status="success",
#         message="Interviewer retrieved successfully",
#         data={"interviewer": resp}
#     )


# @router.put("/{interviewer_id}", response_model=StandardResponse)
# def update_interviewer(
#     interviewer_id: int,
#     payload: InterviewerCreate,
#     current_user: User = Depends(get_current_user),
#     db: Session = Depends(get_db)
# ):
#     """
#     Update an Interviewer.
#     Only the creator can update.
#     """
#     interviewer = db.query(Interviewer).filter(
#         Interviewer.id == interviewer_id,
#         Interviewer.created_by == current_user.id
#     ).first()

#     if not interviewer:
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Interviewer not found")

#     interviewer.name = payload.name
#     interviewer.skills = ",".join(payload.skills)
#     interviewer.experience = payload.experience
#     interviewer.mobile = payload.mobile
#     interviewer.email = payload.email
#     interviewer.updated_at = datetime.utcnow()

#     db.commit()
#     db.refresh(interviewer)

#     resp = InterviewerResponse.from_orm(interviewer)
#     return StandardResponse(
#         status="success",
#         message="Interviewer updated successfully",
#         data={"interviewer": resp}
#     )


# @router.delete("/{interviewer_id}", response_model=StandardResponse)
# def delete_interviewer(
#     interviewer_id: int,
#     current_user: User = Depends(get_current_user),
#     db: Session = Depends(get_db)
# ):
#     """
#     Delete an Interviewer permanently.
#     Only the creator can delete.
#     """
#     interviewer = db.query(Interviewer).filter(
#         Interviewer.id == interviewer_id,
#         Interviewer.created_by == current_user.id
#     ).first()

#     if not interviewer:
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Interviewer not found")

#     db.delete(interviewer)
#     db.commit()

#     return StandardResponse(
#         status="success",
#         message="Interviewer deleted successfully",
#         data=None
#     )


from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from pydantic import BaseModel
import json

# ---------------- Import models and DB session ----------------
from app.models.database import get_db
from app.models.interviewer import Interviewer
from app.models.user import User
from app.auth import get_current_user  # Authentication dependency

router = APIRouter(prefix="/interviewer", tags=["Interviewer"])

# ---------------- Schemas ----------------
class InterviewerCreate(BaseModel):
    """
    Schema for creating or updating an Interviewer.
    """
    name: str
    skills: List[str] = []  # expects a list from the client

from typing import List
import json

class InterviewerResponse(BaseModel):
    id: int
    name: str
    skills: List[str]
    email: str
    created_by: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

    @classmethod
    def from_orm(cls, obj):
        # Fix: make sure skills is always a Python list
        skills = []
        if obj.skills:
            try:
                parsed = json.loads(obj.skills)
                if isinstance(parsed, list):
                    skills = parsed
                else:
                    # kabhi kabhi string me aa jaye
                    skills = [str(parsed)]
            except json.JSONDecodeError:
                # agar malformed string ho to empty list
                skills = []
        return cls(
            id=obj.id,
            name=obj.name,
            skills=skills,
            email=obj.email,
            created_by=obj.created_by,
            created_at=obj.created_at,
            updated_at=obj.updated_at
        )


class StandardResponse(BaseModel):
    """
    Standardized API response wrapper.
    """
    status: str  # 'success' or 'error'
    message: str
    data: dict | list | None = None

# ---------------- Routes ----------------
@router.post("/", response_model=StandardResponse, status_code=status.HTTP_201_CREATED)
def create_interviewer(
    payload: InterviewerCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new Interviewer.
    """
    interviewer = Interviewer(
        name=payload.name,
        skills=json.dumps(payload.skills),  # store as JSON string
        created_by=current_user.id,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )

    db.add(interviewer)
    db.commit()
    db.refresh(interviewer)

    response = InterviewerResponse.from_orm(interviewer)
    return StandardResponse(
        status="success",
        message="Interviewer created successfully",
        data={"interviewer": response}
    )


@router.get("/", response_model=StandardResponse)
def get_all_interviewers(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retrieve all Interviewers created by the authenticated user.
    """
    interviewers = db.query(Interviewer).filter(Interviewer.created_by == current_user.id).all()
    data = [InterviewerResponse.from_orm(i) for i in interviewers]

    return StandardResponse(
        status="success",
        message=f"{len(data)} interviewer(s) retrieved successfully",
        data={"interviewers": data}
    )


@router.get("/{interviewer_id}", response_model=StandardResponse)
def get_interviewer(
    interviewer_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retrieve a single Interviewer by ID.
    """
    interviewer = db.query(Interviewer).filter(
        Interviewer.id == interviewer_id,
        Interviewer.created_by == current_user.id
    ).first()

    if not interviewer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interviewer not found"
        )

    response = InterviewerResponse.from_orm(interviewer)
    return StandardResponse(
        status="success",
        message="Interviewer retrieved successfully",
        data={"interviewer": response}
    )


@router.put("/{interviewer_id}", response_model=StandardResponse)
def update_interviewer(
    interviewer_id: int,
    payload: InterviewerCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update an Interviewer completely.
    """
    interviewer = db.query(Interviewer).filter(
        Interviewer.id == interviewer_id,
        Interviewer.created_by == current_user.id
    ).first()

    if not interviewer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interviewer not found"
        )

    interviewer.name = payload.name
    interviewer.skills = json.dumps(payload.skills)
    interviewer.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(interviewer)

    response = InterviewerResponse.from_orm(interviewer)
    return StandardResponse(
        status="success",
        message="Interviewer updated successfully",
        data={"interviewer": response}
    )


@router.delete("/{interviewer_id}", response_model=StandardResponse)
def delete_interviewer(
    interviewer_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete an Interviewer permanently.
    """
    interviewer = db.query(Interviewer).filter(
        Interviewer.id == interviewer_id,
        Interviewer.created_by == current_user.id
    ).first()

    if not interviewer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interviewer not found"
        )

    db.delete(interviewer)
    db.commit()

    return StandardResponse(
        status="success",
        message="Interviewer deleted successfully",
        data=None
    )
