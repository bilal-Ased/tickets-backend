import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./tickets.db")
API_TIMEOUT = int(os.getenv("API_TIMEOUT", "60"))
BATCH_SIZE = int(os.getenv("BATCH_SIZE", "100"))
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))
SECRET_KEY = str(os.getenv("SERCRET_KEY"))