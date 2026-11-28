import os
from dotenv import load_dotenv
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:YOUR_MYSQL_PASSWORD@127.0.0.1:3306/cloud225_db?charset=utf8mb4")
JWT_SECRET = os.getenv("JWT_SECRET", "development-only-change-me")
JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "1440"))
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "").strip()
CORS_ORIGINS = [x.strip() for x in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173,http://localhost:5174,http://127.0.0.1:5174").split(",") if x.strip()]
API_PREFIX = os.getenv("API_PREFIX", "/api")
