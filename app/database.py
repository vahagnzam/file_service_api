from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Local PostgreSQL connection (see docker-compose.yml)
DATABASE_URL = "postgresql+psycopg2://postgres:postgres@localhost:5434/filesdb"

engine = create_engine(DATABASE_URL, echo=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()