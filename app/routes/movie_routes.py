from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Movie
from app.schema.schema import MovieCreate, MovieUpdate, MovieResponse
from app.auth import get_current_user, admin_required

router = APIRouter(tags=["Movies"])


# add movie

@router.post("/movies", response_model=MovieResponse)
def add_movie(movie: MovieCreate, db: Session = Depends(get_db), current_user=Depends(admin_required)):

    new_movie = Movie(title=movie.title, genre=movie.genre, language=movie.language, duration=movie.duration)

    db.add(new_movie)

    db.commit()

    db.refresh(new_movie)

    return new_movie


# view all movies

@router.get("/movies", response_model=list[MovieResponse])
def view_movies(skip: int = 0, limit: int = 10, db: Session = Depends(get_db), current_user=Depends(get_current_user)):

    movies = db.query(Movie).offset(skip).limit(limit).all()

    return movies


# search by genre

@router.get("/movies/genre/{genre}", response_model=list[MovieResponse])
def search_by_genre(genre: str, db: Session = Depends(get_db), current_user=Depends(get_current_user)):

    movies = db.query(Movie).filter(Movie.genre.ilike(f"%{genre}%")).all()

    return movies


# search by language

@router.get("/movies/language/{language}", response_model=list[MovieResponse])
def search_by_language(language: str, db: Session = Depends(get_db), current_user=Depends(get_current_user)):

    movies = db.query(Movie).filter(Movie.language.ilike(f"%{language}%")).all()

    return movies


# view single movie

@router.get("/movies/{movie_id}", response_model=MovieResponse)
def view_movie(movie_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):

    movie = db.query(Movie).filter(Movie.id == movie_id).first()

    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    return movie


# update movie

@router.put("/movies/{movie_id}", response_model=MovieResponse)
def update_movie(movie_id: int, movie_data: MovieUpdate, db: Session = Depends(get_db), current_user=Depends(admin_required)):

    movie = db.query(Movie).filter(Movie.id == movie_id).first()

    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    movie.title = movie_data.title
    movie.genre = movie_data.genre
    movie.language = movie_data.language
    movie.duration = movie_data.duration

    db.commit()

    db.refresh(movie)

    return movie


# delete movie

@router.delete("/movies/{movie_id}")
def delete_movie(movie_id: int, db: Session = Depends(get_db), current_user=Depends(admin_required)):

    movie = db.query(Movie).filter(Movie.id == movie_id).first()

    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    db.delete(movie)

    db.commit()

    return {"message": "Movie deleted successfully"}