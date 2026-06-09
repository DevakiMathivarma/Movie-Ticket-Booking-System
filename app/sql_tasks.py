from fastapi import  Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from app.db import get_db
from app.models import User, Movie, Theater, Show, Booking


# find the most booked movie
def get_most_booked_movie(db: Session = Depends(get_db)):

    result = db.query(
        Movie.id,
        Movie.title,
        func.count(Booking.id).label("total_bookings")
    ).join(
        Show,
        Movie.id == Show.movie_id
    ).join(
        Booking,
        Show.id == Booking.show_id
    ).filter(
        Booking.status == "booked"
    ).group_by(
        Movie.id,
        Movie.title
    ).order_by(
        desc("total_bookings")
    ).first()

    return result


# calculate total revenue by movie

def get_total_revenue_by_movie(db: Session = Depends(get_db)):

    result = db.query(
        Movie.id,
        Movie.title,
        func.sum(Show.ticket_price).label("total_revenue")
    ).join(
        Show,
        Movie.id == Show.movie_id
    ).join(
        Booking,
        Show.id == Booking.show_id
    ).filter(
        Booking.status == "booked"
    ).group_by(
        Movie.id,
        Movie.title
    ).all()

    return result


# list fully booked shows

def get_fully_booked_shows(db: Session = Depends(get_db)):

    result = db.query(
        Show.id.label("show_id"),
        Movie.title,
        Theater.theater_name,
        Show.show_time
    ).join(
        Movie,
        Show.movie_id == Movie.id
    ).join(
        Theater,
        Show.theater_id == Theater.id
    ).filter(
        Show.available_seats == 0
    ).all()

    return result


# find top 5 customers by bookings


def get_top_customers(db: Session = Depends(get_db)):

    result = db.query(
        User.id,
        User.username,
        func.count(Booking.id).label("total_bookings")
    ).join(
        Booking,
        User.id == Booking.user_id
    ).filter(
        Booking.status == "booked"
    ).group_by(
        User.id,
        User.username
    ).order_by(
        desc("total_bookings")
    ).limit(5).all()

    return result


# generate daily booking report

def get_daily_booking_report(db: Session = Depends(get_db)):

    result = db.query(
        func.date(Booking.booking_time).label("booking_date"),
        func.count(Booking.id).label("total_bookings")
    ).filter(
        Booking.status == "booked"
    ).group_by(
        func.date(Booking.booking_time)
    ).order_by(
        func.date(Booking.booking_time).desc()
    ).all()

    return result


# generate daily revenue report


def get_daily_revenue_report(db: Session = Depends(get_db)):

    result = db.query(
        func.date(Booking.booking_time).label("booking_date"),
        func.count(Booking.id).label("tickets_sold"),
        func.sum(Show.ticket_price).label("total_revenue")
    ).join(
        Show,
        Booking.show_id == Show.id
    ).filter(
        Booking.status == "booked"
    ).group_by(
        func.date(Booking.booking_time)
    ).order_by(
        func.date(Booking.booking_time).desc()
    ).all()

    return result


# rank movies by ticket sales using window function

def rank_movies_by_ticket_sales(db: Session = Depends(get_db)):

    result = db.query(
        Movie.id,
        Movie.title,
        func.count(Booking.id).label("tickets_sold"),
        func.rank().over(
            order_by=func.count(Booking.id).desc()
        ).label("movie_rank")
    ).join(
        Show,
        Movie.id == Show.movie_id
    ).join(
        Booking,
        Show.id == Booking.show_id
    ).filter(
        Booking.status == "booked"
    ).group_by(
        Movie.id,
        Movie.title
    ).all()

    return result


# find highest revenue generating movie
def get_highest_revenue_movie(db: Session = Depends(get_db)):

    result = db.query(
        Movie.id,
        Movie.title,
        func.sum(Show.ticket_price).label("revenue")
    ).join(
        Show,
        Movie.id == Show.movie_id
    ).join(
        Booking,
        Show.id == Booking.show_id
    ).filter(
        Booking.status == "booked"
    ).group_by(
        Movie.id,
        Movie.title
    ).order_by(
        desc("revenue")
    ).first()

    return result


# generate show wise revenue report

def get_show_wise_revenue(db: Session = Depends(get_db)):

    result = db.query(
        Show.id.label("show_id"),
        Movie.title,
        func.count(Booking.id).label("tickets_sold"),
        (func.count(Booking.id) * Show.ticket_price).label("revenue")
    ).join(
        Movie,
        Show.movie_id == Movie.id
    ).outerjoin(
        Booking,
        (Booking.show_id == Show.id) &
        (Booking.status == "booked")
    ).group_by(
        Show.id,
        Movie.title,
        Show.ticket_price
    ).all()

    return result