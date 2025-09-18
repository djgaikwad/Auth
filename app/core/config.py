from pydantic import BaseModel
import os

class Settings(BaseModel):
    SECRET_KEY: str = os.getenv("SECRET_KEY", "change-me")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
    DATA_FILE: str = os.getenv("DATA_FILE", "./data/users.csv")
    REQUESTS_FILE: str = os.getenv("REQUESTS_FILE", "./data/requests.csv")

settings = Settings()
