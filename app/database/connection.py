from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import get_settings

settings = get_settings()

# DATABASE_URL = "postgresql://postgres:123456@localhost:5432/autoescola"
# DATABASE_URL = "postgresql://postgres:123456@localhost:5432/meubanco"

engine = create_engine(settings.database_url)

BaseModel = declarative_base()

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)