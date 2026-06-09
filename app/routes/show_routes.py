from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Show, Movie, Theater, Booking
from app.schema.schema import ShowCreate, ShowUpdate, ShowResponse
from app.auth import get_current_user, admin_required

router = APIRouter(tags=["Shows"])


# create show

@router.post("/shows", response_model=ShowResponse)
def create_show(show: ShowCreate, db: Session = Depends(get_db), current_user=Depends(admin_required)):

    movie = db.query(Movie).filter(Movie.id == show.movie_id).first()

    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    theater = db.query(Theater).filter(Theater.id == show.theater_id).first()

    if not theater:
        raise HTTPException(status_code=404, detail="Theater not found")

    if show.show_time <= datetime.utcnow():
        raise HTTPException(status_code=400, detail="Show time must be in the future")

    new_show = Show(
        movie_id=show.movie_id,
        theater_id=show.theater_id,
        show_time=show.show_time,
        ticket_price=show.ticket_price,
        available_seats=theater.total_seats
    )

    db.add(new_show)

    db.commit()

    db.refresh(new_show)

    return new_show


# view all shows

@router.get("/shows", response_model=list[ShowResponse])
def view_shows(skip: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=100), db: Session = Depends(get_db), current_user=Depends(get_current_user)):

    shows = db.query(Show).offset(skip).limit(limit).all()

    return shows


# view single show

@router.get("/shows/{show_id}", response_model=ShowResponse)
def view_show(show_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):

    show = db.query(Show).filter(Show.id == show_id).first()

    if not show:
        raise HTTPException(status_code=404, detail="Show not found")

    return show


# view shows by movie

@router.get("/shows/movie/{movie_id}", response_model=list[ShowResponse])
def view_shows_by_movie(movie_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):

    movie = db.query(Movie).filter(Movie.id == movie_id).first()

    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    shows = db.query(Show).filter(Show.movie_id == movie_id).all()

    return shows


# update show timing

@router.put("/shows/{show_id}", response_model=ShowResponse)
def update_show(show_id: int, show_data: ShowUpdate, db: Session = Depends(get_db), current_user=Depends(admin_required)):

    show = db.query(Show).filter(Show.id == show_id).first()

    if not show:
        raise HTTPException(status_code=404, detail="Show not found")

    if show_data.show_time <= datetime.utcnow():
        raise HTTPException(status_code=400, detail="Show time must be in the future")

    show.show_time = show_data.show_time

    db.commit()

    db.refresh(show)

    return show


# delete show

@router.delete("/shows/{show_id}")
def delete_show(show_id: int, db: Session = Depends(get_db), current_user=Depends(admin_required)):

    show = db.query(Show).filter(Show.id == show_id).first()

    if not show:
        raise HTTPException(status_code=404, detail="Show not found")

    booking = db.query(Booking).filter(
        Booking.show_id == show_id,
        Booking.status == "booked"
    ).first()

    if booking:
        raise HTTPException(status_code=400, detail="Cannot delete show with existing bookings")

    db.delete(show)

    db.commit()

    return {"message": "Show deleted successfully"}