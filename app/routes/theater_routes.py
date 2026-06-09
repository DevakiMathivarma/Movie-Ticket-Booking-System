from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Theater, Show
from app.schema.schema import TheaterCreate, TheaterUpdate, TheaterResponse
from app.auth import get_current_user, admin_required

router = APIRouter(tags=["Theaters"])


# add theater

@router.post("/theaters", response_model=TheaterResponse)
def add_theater(theater: TheaterCreate, db: Session = Depends(get_db), current_user=Depends(admin_required)):

    existing_theater = db.query(Theater).filter(
        Theater.theater_name == theater.theater_name.strip(),
        Theater.location == theater.location.strip()
    ).first()

    if existing_theater:
        raise HTTPException(status_code=400, detail="Theater already exists in this location")

    new_theater = Theater(
        theater_name=theater.theater_name.strip(),
        location=theater.location.strip(),
        total_seats=theater.total_seats
    )

    db.add(new_theater)

    db.commit()

    db.refresh(new_theater)

    return new_theater


# view all theaters

@router.get("/theaters", response_model=list[TheaterResponse])
def view_theaters(skip: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=100), db: Session = Depends(get_db), current_user=Depends(get_current_user)):

    theaters = db.query(Theater).offset(skip).limit(limit).all()

    return theaters


# view single theater

@router.get("/theaters/{theater_id}", response_model=TheaterResponse)
def view_theater(theater_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):

    theater = db.query(Theater).filter(Theater.id == theater_id).first()

    if not theater:
        raise HTTPException(status_code=404, detail="Theater not found")

    return theater


# search theater by location

@router.get("/theaters/location/{location}", response_model=list[TheaterResponse])
def search_theater_by_location(location: str, db: Session = Depends(get_db), current_user=Depends(get_current_user)):

    theaters = db.query(Theater).filter(
        Theater.location.ilike(f"%{location}%")
    ).all()

    if not theaters:
        raise HTTPException(status_code=404, detail="No theaters found")

    return theaters


# update theater

@router.put("/theaters/{theater_id}", response_model=TheaterResponse)
def update_theater(theater_id: int, theater_data: TheaterUpdate, db: Session = Depends(get_db), current_user=Depends(admin_required)):

    theater = db.query(Theater).filter(
        Theater.id == theater_id
    ).first()

    if not theater:
        raise HTTPException(status_code=404, detail="Theater not found")

    duplicate_theater = db.query(Theater).filter(
        Theater.theater_name == theater_data.theater_name.strip(),
        Theater.location == theater_data.location.strip(),
        Theater.id != theater_id
    ).first()

    if duplicate_theater:
        raise HTTPException(status_code=400, detail="Theater already exists in this location")

    theater.theater_name = theater_data.theater_name.strip()
    theater.location = theater_data.location.strip()
    theater.total_seats = theater_data.total_seats

    db.commit()

    db.refresh(theater)

    return theater


# delete theater

@router.delete("/theaters/{theater_id}")
def delete_theater(theater_id: int, db: Session = Depends(get_db), current_user=Depends(admin_required)):

    theater = db.query(Theater).filter(
        Theater.id == theater_id
    ).first()

    if not theater:
        raise HTTPException(status_code=404, detail="Theater not found")

    existing_show = db.query(Show).filter(
        Show.theater_id == theater_id
    ).first()

    if existing_show:
        raise HTTPException(status_code=400, detail="Cannot delete theater with active shows")

    db.delete(theater)

    db.commit()

    return {"message": "Theater deleted successfully"}