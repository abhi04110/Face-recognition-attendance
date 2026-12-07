import os

from dotenv import load_dotenv


load_dotenv()


DATABASE_URL = os.getenv(
    "DATABASE_URL"
)


SECRET_KEY = os.getenv(
    "SECRET_KEY",
    "change-this-secret-key"
)


ALGORITHM = "HS256"


ACCESS_TOKEN_EXPIRE_MINUTES = 60


EMBEDDING_DIMENSION = 512


SIMILARITY_THRESHOLD = 0.45


DEFAULT_ADMIN_EMAIL = os.getenv(
    "DEFAULT_ADMIN_EMAIL",
    "admin@example.com"
)


DEFAULT_ADMIN_PASSWORD = os.getenv(
    "DEFAULT_ADMIN_PASSWORD",
    "Admin@123"
)