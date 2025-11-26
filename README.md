🌊 OceanAI — AI Writing Assistant + Login System

OceanAI is a lightweight AI-powered writing assistant built with FastAPI, JavaScript, and Hugging Face Transformers.
Users can generate summaries, store chat history, and export their content in downloadable formats (PDF, TXT, MD).
A fully functional Login & Signup System is included using MySQL, JWT tokens, and hashed passwords.

🚀 Features
✨ AI Writing Assistant

Generate clean summaries using a Hugging Face BART model

Maintain chat history on the client

Export generated text to:

PDF

TXT

Markdown (MD)

🔐 Authentication System

User Signup

User Login

Password hashing via Passlib

JWT Token-based authentication

MySQL database integration

🌐 Frontend

Minimal HTML/CSS/JS

AJAX fetch calls to backend

Stores login token in localStorage


1️⃣ Install dependencies

Run:

pip install -r requirements.txt


requirements.txt

fastapi
uvicorn
mysql-connector-python
passlib[bcrypt]
python-jose
reportlab
pypandoc

2️⃣ MySQL Database Setup

Start MySQL and run:

CREATE DATABASE ocean_login;

USE ocean_login;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(100) UNIQUE,
    password_hash VARCHAR(255)
);

3️⃣ Configure Database Connection

backend/database.py

import mysql.connector

def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="22BCE3818",
        database="ocean_login"
    )

4️⃣ Start Backend Server

Run:

uvicorn app:app --reload


Backend will run at:

http://127.0.0.1:8000

🖥 Frontend Setup

Open this file in your browser:

frontend/index.html


The frontend communicates directly with the backend using fetch().

🔑 Authentication Flow
Signup
POST /signup


Body:

{
  "name": "Shreya Gupta",
  "email": "user@example.com",
  "password": "mypassword"
}

Login
POST /login


Returns:

{
  "message": "Login successful",
  "token": "<jwt-token>"
}


Token is stored in localStorage.

📤 Export Feature
Export endpoint:
POST /export


Request:

{
  "content": "Your text here",
  "format": "pdf" | "txt" | "md"
}


Response:

Browser downloads the file automatically

🤖 AI Summarization

OceanAI uses:

facebook/bart-large-cnn


Summarization endpoint:

POST /summarize

🧪 Testing

Use:

http://127.0.0.1:8000/docs


to test all API endpoints interactively using Swagger UI.

🛡 Security

Passwords stored only as hashes

JWT tokens ensure session security

CORS configured for frontend access

No plaintext passwords saved anywhere

📌 Future Improvements

Dark mode UI

Database-stored chat history

Multi-format export templates

Role-based authentication

Deploy to cloud (Render / Railway)