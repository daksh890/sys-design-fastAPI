from pydantic import BaseModel
from typing import List
from datetime import datetime

class BaseSchema(BaseModel):
    class Config:
        orm_mode = True

class DateCreate(BaseSchema):
    value:int

class DataItem(BaseSchema):
    id:int
    value:int
    created_at:datetime | None = None
    updated_at:datetime | None = None  

class DataListRespone(BaseSchema):
    data:List[DataItem]