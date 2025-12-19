CREATE DATABASE IF NOT EXISTS hotel_db;
USE hotel_db;

CREATE TABLE users (
    id VARCHAR(36) PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(128) NOT NULL
);

CREATE TABLE room (
    id VARCHAR(36) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    num_rooms INT NOT NULL,
    price_per_night FLOAT NOT NULL,
    floor INT NOT NULL,
    photos TEXT
);

CREATE TABLE package (
    id VARCHAR(36) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    discount FLOAT NOT NULL
);

CREATE TABLE designation (
    id VARCHAR(36) PRIMARY KEY,
    room_id VARCHAR(36) NOT NULL,
    package_id VARCHAR(36),
    client_name VARCHAR(100) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    total_cost FLOAT NOT NULL,
    duration_type VARCHAR(20),
    duration_value INT,
    FOREIGN KEY (room_id) REFERENCES room(id),
    FOREIGN KEY (package_id) REFERENCES package(id)
);

CREATE TABLE reservation (
    id VARCHAR(36) PRIMARY KEY,
    room_id VARCHAR(36) NOT NULL,
    client_name VARCHAR(100) NOT NULL,
    phone_number VARCHAR(20),
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    duration_value INT NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    FOREIGN KEY (room_id) REFERENCES room(id)
);

CREATE TABLE `transaction` (
    id VARCHAR(36) PRIMARY KEY,
    type VARCHAR(20) NOT NULL,
    amount FLOAT NOT NULL,
    reason VARCHAR(200) NOT NULL,
    date DATE NOT NULL
);