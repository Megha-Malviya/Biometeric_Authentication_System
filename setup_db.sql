-- Run this in MySQL Workbench, phpMyAdmin, or command line (mysql -u root -p < setup_db.sql)
CREATE DATABASE IF NOT EXISTS biometric_db;
USE biometric_db;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    face_encoding TEXT NOT NULL
);