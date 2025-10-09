from sqlalchemy import Column, Integer
from .user_db import Base, TimestampMixin

class DataItem(Base, TimestampMixin):
    __tablename__ = "data_items"
    
    id = Column(Integer, primary_key=True, index=True)
    value = Column(Integer, nullable=False)