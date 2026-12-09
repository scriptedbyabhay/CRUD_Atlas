from sqlalchemy import String, Column, Integer, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from database import Base
# Import the 'Base' class from 'database.py'

class Country(Base):
    # Inherits from Base which in turn inherits from 'DeclarativeBase'
    __tablename__ = "countries"
    
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
        # nullable=False means that the field cannot be NULL
        
    capital: Mapped[str] = mapped_column(String(100), nullable=False)
    region: Mapped[str] = mapped_column(String(100), nullable=False)
    
 
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    
    username = Column(
        String, 
        unique=True,
        index=True,
        nullable=False
    )    
    
    hashed_password = Column(
        String, 
        default="user"
    )
    
    is_active = Column(
        Boolean,
        default=True
    )