from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm

from sqlalchemy.orm import Session

from app.db import get_db

from app.models import User

from app.schema.schema import (
    UserCreate,
    UserResponse,
    Token,
    UserLogin
)

from app.auth import (
    hash_password,
    verify_password,
    create_access_token
)

router = APIRouter(
    tags=["Authentication"]
)


# register

@router.post(
    "/register",
    response_model=UserResponse
)
def register(
        user: UserCreate,
        db: Session = Depends(get_db)
):

    existing_user = db.query(User).filter(
        User.email == user.email
    ).first()

    if existing_user:

        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    new_user = User(
        username=user.username,
        email=user.email,
        password=hash_password(user.password),
        role="customer"
    )

    db.add(new_user)

    db.commit()

    db.refresh(new_user)

    return new_user


# login
@router.post( "/login",response_model=Token)
def login(
        user: UserLogin,
        db: Session = Depends(get_db)
):

    db_user = db.query(User).filter(
        User.email == user.email
    ).first()

    if not db_user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not verify_password(
            user.password,
            db_user.password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    access_token = create_access_token(
        {
            "user_id": db_user.id,
            "role": db_user.role
        }
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }