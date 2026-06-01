CREATE DATABASE IF NOT EXISTS flask_examen_final;

USE flask_examen_final;


CREATE TABLE IF NOT EXISTS users(
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    fecha_registro DATETIME DEFAULT NOW(),
    ultimo_login DATE
);

CREATE TABLE IF NOT EXISTS favorites(
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_user INT NOT NULL,
    name VARCHAR(150) NOT NULL,
    gender VARCHAR(150) NOT NULL,
    image VARCHAR(255) NOT NULL,

    Foreign Key(id_user) REFERENCES users(id)

)