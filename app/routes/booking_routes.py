from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Booking, Show
from app.schema.schema import BookingCreate, BookingResponse
from app.auth import get_current_user, customer_required

router = APIRouter(tags=["Bookings"])


# book ticket

@router.post("/bookings", response_model=BookingResponse)
def book_ticket(booking: BookingCreate, db: Session = Depends(get_db), current_user=Depends(customer_required)):

    show = db.query(Show).filter(Show.id == booking.show_id).first()

    if not show:
        raise HTTPException(status_code=404, detail="Show not found")

    if show.show_time <= datetime.utcnow():
        raise HTTPException(status_code=400, detail="Cannot book tickets for past shows")

    if show.available_seats <= 0:
        raise HTTPException(status_code=400, detail="No seats available")

    existing_booking = db.query(Booking).filter(
        Booking.show_id == booking.show_id,
        Booking.seat_number == booking.seat_number,
        Booking.status == "booked"
    ).first()

    if existing_booking:
        raise HTTPException(status_code=400, detail="Seat already booked")

    new_booking = Booking(
        user_id=current_user.id,
        show_id=booking.show_id,
        seat_number=booking.seat_number,
        status="booked"
    )

    show.available_seats -= 1

    db.add(new_booking)

    db.commit()

    db.refresh(new_booking)

    return new_booking


# cancel ticket

@router.put("/bookings/{booking_id}/cancel")
def cancel_ticket(booking_id: int, db: Session = Depends(get_db), current_user=Depends(customer_required)):

    booking = db.query(Booking).filter(
        Booking.id == booking_id
    ).first()

    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    if booking.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="You can cancel only your own booking")

    if booking.status == "cancelled":
        raise HTTPException(status_code=400, detail="Booking already cancelled")

    show = db.query(Show).filter(
        Show.id == booking.show_id
    ).first()

    booking.status = "cancelled"

    show.available_seats += 1

    db.commit()

    return {"message": "Ticket cancelled successfully"}


# view own bookings

@router.get("/my-bookings", response_model=list[BookingResponse])
def view_my_bookings(db: Session = Depends(get_db), current_user=Depends(customer_required)):

    bookings = db.query(Booking).filter(
        Booking.user_id == current_user.id
    ).all()

    return bookings


# view available seats

@router.get("/shows/{show_id}/available-seats")
def view_available_seats(show_id: int, db: Session = Depends(get_db), current_user=Depends(customer_required)):

    show = db.query(Show).filter(
        Show.id == show_id
    ).first()

    if not show:
        raise HTTPException(status_code=404, detail="Show not found")

    booked_seats = db.query(Booking.seat_number).filter(
        Booking.show_id == show_id,
        Booking.status == "booked"
    ).all()

    return {
        "show_id": show.id,
        "available_seats": show.available_seats,
        "booked_seats": [seat[0] for seat in booked_seats]
    }

