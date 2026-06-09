from pydantic import BaseModel, Field, EmailStr, ConfigDict
from datetime import datetime


# user schemas

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=100)
    email: EmailStr


class UserCreate(UserBase):
    password: str = Field(..., min_length=6, max_length=50)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(UserBase):
    id: int
    role: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# movie schemas

class MovieBase(BaseModel):
    title: str = Field(..., min_length=2, max_length=150)
    genre: str = Field(..., min_length=2, max_length=100)
    language: str = Field(..., min_length=2, max_length=100)
    duration: int = Field(..., gt=0)


class MovieCreate(MovieBase):
    pass


class MovieUpdate(MovieBase):
    pass


class MovieResponse(MovieBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# theater schemas

class TheaterBase(BaseModel):
    theater_name: str = Field(..., min_length=2, max_length=150)
    location: str = Field(..., min_length=2, max_length=255)
    total_seats: int = Field(..., gt=0)


class TheaterCreate(TheaterBase):
    pass


class TheaterUpdate(TheaterBase):
    pass


class TheaterResponse(TheaterBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# show schemas

class ShowBase(BaseModel):
    movie_id: int
    theater_id: int
    show_time: datetime
    ticket_price: float = Field(..., gt=0)


class ShowCreate(ShowBase):
    pass


class ShowUpdate(BaseModel):
    show_time: datetime


class ShowResponse(ShowBase):
    id: int
    available_seats: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# booking schemas

class BookingBase(BaseModel):
    show_id: int
    seat_number: str = Field(..., min_length=1, max_length=20)


class BookingCreate(BookingBase):
    pass


class BookingResponse(BookingBase):
    id: int
    user_id: int
    booking_time: datetime
    status: str

    model_config = ConfigDict(from_attributes=True)


# token schemas

class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    user_id: int | None = None