from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import create_engine, URL
from sqlalchemy.orm import DeclarativeBase, sessionmaker

ROOT = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / ".env", extra="ignore")
    db_host: str = "127.0.0.1"
    db_port: int = 5432
    db_name: str = "job_tracker_db"
    db_user: str = "postgres"
    db_password: str

settings = Settings()
url = URL.create("postgresql+psycopg", username=settings.db_user,
                 password=settings.db_password, host=settings.db_host,
                 port=settings.db_port, database=settings.db_name)
engine = create_engine(url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

def get_db():
    with SessionLocal() as db:
        yield db
