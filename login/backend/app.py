from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from database import get_db
from models import SignupRequest, LoginRequest
from auth import hash_password, verify_password, create_token

app = FastAPI()

# ------------------- CORS FIX -------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],   # <-- VERY important
    allow_headers=["*"],   # <-- VERY important
)

# Handle ALL OPTIONS requests (fixes 405)
@app.options("/{rest_of_path:path}")
async def options_handler(rest_of_path: str):
    return Response(status_code=200)
# ------------------------------------------------


@app.post("/signup")
def signup(data: SignupRequest):
    db = get_db()
    cursor = db.cursor()

    cursor.execute("SELECT id FROM users WHERE email=%s", (data.email,))
    if cursor.fetchone():
        raise HTTPException(status_code=400, detail="Email already exists")

    hashed = hash_password(data.password)

    cursor.execute(
        "INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)",
        (data.name, data.email, hashed)
    )
    db.commit()

    return {"message": "Signup successful"}


@app.post("/login")
def login(data: LoginRequest):
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM users WHERE email=%s", (data.email,))
    user = cursor.fetchone()

    if not user:
        raise HTTPException(status_code=400, detail="Invalid email or password")

    if not verify_password(data.password, user["password_hash"]):
        raise HTTPException(status_code=400, detail="Invalid email or password")

    token = create_token(user["id"])

    return {
        "message": "Login successful",
        "token": token
    }
