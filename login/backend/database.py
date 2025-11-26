import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

def get_db():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password=os.getenv(""),
        database="login_system"
    )
    return connection
