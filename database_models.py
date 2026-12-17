from sqlalchemy import Column,Integer,String,Float,Date,ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base=declarative_base()

class Expense(Base):

    __tablename__="expenses"

    id=Column(Integer,primary_key=True,index=True)
    title=Column(String)
    amount=Column(Float)
    category=Column(String)
    description=Column(String)
    date=Column(Date,nullable=False)
    user_id=Column(Integer,ForeignKey("users.id"),nullable=False)
    user = relationship("User",back_populates="expenses")

class User(Base):

    __tablename__="users"

    id=Column(Integer,primary_key=True)
    username=Column(String,nullable=False)
    email=Column(String,unique=True,nullable=False)
    hashed_password=Column(String,nullable=False)
    expenses = relationship("Expense", back_populates="user")