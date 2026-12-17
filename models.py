from pydantic import BaseModel,Field
from datetime import date as Date

class Expense(BaseModel):
    title:str
    amount:float
    category:str
    description:str
    date:Date = Field(default_factory = Date.today)


class UserCreate(BaseModel):
    username:str
    email:str
    password:str = Field(min_length=8)


class UserLogin(BaseModel):
    email:str
    password:str