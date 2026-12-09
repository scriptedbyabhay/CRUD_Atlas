from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker, Session
from typing import Generator

# Database URL
DATABASE_URL = "sqlite:///./countries.db" 

# Create database engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

    # Why do we need check_same_thread=False?
    # SQLite normally restricts a database connection to the thread that created it. FastAPI can execute synchronous endpoint functions using different threads.

    # This setting allows the connection to be used across threads. It doesn't mean that we should share one SQLAlchemy session indiscriminately across requests.

# Base class for all database models
class Base(DeclarativeBase):
    pass
    # Every SQLAlchemy model we create will inherit from this class

# Create database session factory
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    
    try:
        yield db
        # Why are we using yield instead of return?
            # Because we want to provide the database session to the endpoint and then execute cleanup code after the endpoint finishes.
        
    finally:
        db.close()
        # What is Dependency Injection?