from fastapi import FastAPI
from app.db import Base, engine, SessionLocal
from app.models import User
from app.auth import hash_password

from app.routes.movie_routes import router as movie_routes
from app.routes.theater_routes import router as theater_routes
from app.routes.booking_routes import router as booking_routes
from app.routes.user_routes import router as user_router
from app.routes.show_routes import router as show_routes

Base.metadata.create_all(bind=engine)

app = FastAPI()


app.include_router(movie_routes)

app.include_router(theater_routes)

app.include_router(booking_routes)

app.include_router(user_router)

app.include_router(show_routes)


# create default admin

db = SessionLocal()

admin = db.query(User).filter(
    User.username == "admin"
).first()

if not admin:

    admin = User(
        username="admin",
        email="admin@gmail.com",
        password=hash_password("admin123"),
        role="admin"
    )

    db.add(admin) 

    db.commit()

db.close()