CREATE DATABASE IF NOT EXISTS military_recruitment;
USE military_recruitment;

CREATE TABLE IF NOT EXISTS managers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS zones (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    responsible_name VARCHAR(100) NOT NULL,
    grade VARCHAR(50) NOT NULL,
    phone VARCHAR(20) UNIQUE NOT NULL,
    password VARCHAR(50) NOT NULL,
    manager_id INT NOT NULL,
    FOREIGN KEY (manager_id) REFERENCES managers(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS recruits (
    id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    address TEXT NOT NULL,
    dob DATE NOT NULL,
    birthplace VARCHAR(100) NOT NULL,
    height FLOAT NOT NULL,
    blood_group VARCHAR(5) NOT NULL,
    status ENUM('apt', 'inapt') NOT NULL,
    phone VARCHAR(20) NOT NULL,
    id_card VARCHAR(50) UNIQUE NOT NULL,
    zone_id INT NOT NULL,
    FOREIGN KEY (zone_id) REFERENCES zones(id) ON DELETE CASCADE
);