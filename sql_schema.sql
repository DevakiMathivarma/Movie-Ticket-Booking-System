CREATE TABLE movies (
        id INTEGER NOT NULL, 
        title VARCHAR(150) NOT NULL, 
        genre VARCHAR(100) NOT NULL, 
        language VARCHAR(100) NOT NULL, 
        duration INTEGER NOT NULL, 
        created_at DATETIME, 
        updated_at DATETIME, 
        PRIMARY KEY (id)
)



CREATE TABLE theaters (
        id INTEGER NOT NULL, 
        theater_name VARCHAR(150) NOT NULL, 
        location VARCHAR(255) NOT NULL, 
        total_seats INTEGER NOT NULL, 
        created_at DATETIME, 
        updated_at DATETIME, 
        PRIMARY KEY (id)
)



CREATE TABLE users (
        id INTEGER NOT NULL, 
        username VARCHAR(100) NOT NULL, 
        email VARCHAR(150) NOT NULL, 
        password VARCHAR(255) NOT NULL, 
        role VARCHAR(20) NOT NULL, 
        created_at DATETIME, 
        PRIMARY KEY (id), 
        UNIQUE (email)
)



CREATE TABLE shows (
        id INTEGER NOT NULL, 
        movie_id INTEGER NOT NULL, 
        theater_id INTEGER NOT NULL, 
        show_time DATETIME NOT NULL, 
        ticket_price FLOAT NOT NULL, 
        available_seats INTEGER NOT NULL, 
        created_at DATETIME, 
        PRIMARY KEY (id), 
        FOREIGN KEY(movie_id) REFERENCES movies (id), 
        FOREIGN KEY(theater_id) REFERENCES theaters (id)
)



CREATE TABLE bookings (
        id INTEGER NOT NULL, 
        user_id INTEGER NOT NULL, 
        show_id INTEGER NOT NULL, 
        seat_number VARCHAR(20) NOT NULL, 
        booking_time DATETIME, 
        status VARCHAR(20), 
        PRIMARY KEY (id), 
        CONSTRAINT unique_show_seat UNIQUE (show_id, seat_number), 
        FOREIGN KEY(user_id) REFERENCES users (id), 
        FOREIGN KEY(show_id) REFERENCES shows (id)
)