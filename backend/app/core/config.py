from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Formato: postgresql://<user>:<password>@<host>:<port>/<dbname>
    # Altere com os seus dados do PostgresSQL
    DATABASE_URL : str
    SECRET_KEY : str
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    ALGORITHM : str = 'HS256'
    ACCESS_TOKEN_EXPIRE_MINUTES : int = 1440
    
    # CORS origins (separados por vírgula)
    BACKEND_CORS_ORIGINS: Optional[str] = None
    
    # Admin inicial
    FIRST_ADMIN_EMAIL: Optional[str] = None
    FIRST_ADMIN_PASSWORD: Optional[str] = None

    TESTING: Optional[bool] = False

    class Config:
        env_file = ".env"

settings = Settings()