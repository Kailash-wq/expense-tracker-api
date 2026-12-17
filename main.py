from fastapi import FastAPI,HTTPException,Depends,Query,status
from models import Expense,UserCreate,UserLogin
from database import engine,get_db
import database_models
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date
from security import hash_password,verify_password,create_access_token,SECRET_KEY,ALGORITHM
from fastapi.security import OAuth2PasswordBearer,OAuth2PasswordRequestForm
from jose import JWTError, jwt


app=FastAPI()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

database_models.Base.metadata.create_all(bind=engine)


def get_current_user(token:str=Depends(oauth2_scheme),db:Session=Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = payload.get("sub")

        if user_id is None:
            raise credentials_exception

        user_id = int(user_id)

    except JWTError:
            raise credentials_exception

    except (TypeError,ValueError):
        raise credentials_exception

    db_user = db.query(database_models.User).filter(
        database_models.User.id == user_id
    ).first()

    if db_user is None:
        raise credentials_exception

    return db_user

   

@app.post('/register')
def register_user(user:UserCreate,db:Session=Depends(get_db)):
    
    if db.query(database_models.User).filter(database_models.User.email==user.email).first():
        raise HTTPException(status_code=400,detail="Email already registered")

    hashed_password=hash_password(user.password)
    
    new_user=database_models.User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password
    )
    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500,detail="Registration failed")
    
    return {"message":"User account created successfully"}


@app.post('/login')
def login_user(form_data: OAuth2PasswordRequestForm = Depends(), db:Session=Depends(get_db)):
    db_user=db.query(database_models.User).filter(database_models.User.email==form_data.username).first()
    
    if not db_user:
        raise HTTPException(status_code=401,detail="Invalid email or password")

    if not verify_password(form_data.password,db_user.hashed_password):
        raise HTTPException(status_code=401,detail="Invalid email or password")

    access_token = create_access_token({"sub":str(db_user.id)})
    return {
        "access_token":access_token,
        "token_type":"bearer"
    }



@app.get('/')
def home():
    return {"message":"Expense Tracker API"}

@app.post('/expenses')
def add_expense(expense:Expense,db:Session=Depends(get_db),current_user:database_models.User = Depends(get_current_user)):
    new_expense=database_models.Expense(
        **expense.model_dump(),
        user_id=current_user.id
    )
    db.add(new_expense)
    db.commit()
    db.refresh(new_expense)
    
    return new_expense

@app.get('/expenses')
def get_all_expenses(sort_by:str="amount",order:str="asc",category:str=None,skip:int=Query(0,ge=0),limit:int=Query(5,gt=0,le=100),db:Session=Depends(get_db),current_user:database_models.User=Depends(get_current_user)):
    if sort_by not in ["amount","date","title"]:
        raise HTTPException(status_code=400,detail="Invalid sort field")

    if order not in["asc","desc"]:
        raise HTTPException(status_code=400,detail="Invalid sort order")
    
    query = db.query(database_models.Expense).filter(
        database_models.Expense.user_id == current_user.id
    )
    
    if category is not None:
        query=query.filter(
            database_models.Expense.category.ilike(category)
        )

    sort_column=getattr(database_models.Expense,sort_by)
    sort_expression=sort_column.asc() if order=="asc" else sort_column.desc()
    query=query.order_by(sort_expression,database_models.Expense.id.asc())

    db_expenses=query.offset(skip).limit(limit).all()
    return db_expenses

@app.get('/expenses/summary/category')
def get_summary_category(db:Session=Depends(get_db),current_user : database_models.User = Depends(get_current_user)):
    query=db.query(database_models.Expense).filter(
        database_models.Expense.user_id == current_user.id
    )
    category_summary=query.with_entities(database_models.Expense.category,func.sum(database_models.Expense.amount).label("total")).group_by(database_models.Expense.category).all()
    return [
        {
            "category": row.category,
            "total": row.total
        }
        for row in category_summary
    ]



@app.get('/expenses/summary')
def get_summary(db:Session=Depends(get_db),current_user : database_models.User = Depends(get_current_user)):
    query=db.query(database_models.Expense).filter(
        database_models.Expense.user_id == current_user.id
    )
    count=query.count()
    total_amount=query.with_entities(
        func.sum(database_models.Expense.amount)
    ).scalar()
    average_amount=query.with_entities(
        func.avg(database_models.Expense.amount)
    ).scalar()
    return {
        "total_expenses" : count,
        "total_amount" : total_amount,
        "average_amount" : average_amount
    }

@app.get('/expenses/date')
def date_based_filtering(start_date:date,end_date:date,db:Session=Depends(get_db),current_user : database_models.User = Depends(get_current_user)):
    query=db.query(database_models.Expense).filter(
        database_models.Expense.user_id  == current_user.id
    )
    if start_date<=end_date:
        db_expenses=query.filter(database_models.Expense.date.between(start_date,end_date)).all()
        return db_expenses
    else:
        raise HTTPException(status_code=400,detail="Start date cannot be greater than end date")

@app.get('/expenses/{expense_id}')
def get_expenses_by_id(expense_id:int,db:Session=Depends(get_db),current_user : database_models.User = Depends(get_current_user)):
    query=db.query(database_models.Expense).filter(
        database_models.Expense.user_id == current_user.id
    )
    db_expense=query.filter(database_models.Expense.id==expense_id).first()
    if db_expense is None:
        raise HTTPException(status_code=404,detail="Expense Not Found")    
    return db_expense


@app.delete('/expenses/{expense_id}')
def delete_expense(expense_id:int,db:Session=Depends(get_db),current_user : database_models.User = Depends(get_current_user)):
    query=db.query(database_models.Expense).filter(
        database_models.Expense.user_id == current_user.id
    )
    db_expense=query.filter(database_models.Expense.id==expense_id).first()
    if db_expense is None:   
        raise HTTPException(status_code=404,detail="Expense Not Found")
    
    db.delete(db_expense)
    db.commit()
    return {"message":"Expense deleted successfully"}


@app.put('/expenses/{expense_id}')
def update_expense(expense_id:int,updated_expense:Expense,db:Session=Depends(get_db),current_user : database_models.User = Depends(get_current_user)):
    query = db.query(database_models.Expense).filter(
        database_models.Expense.user_id == current_user.id
    )
    db_expense=query.filter(database_models.Expense.id==expense_id).first()
    if db_expense is None:
       raise HTTPException(status_code=404,detail="Expense Not Found")
    
    db_expense.title=updated_expense.title
    db_expense.amount=updated_expense.amount
    db_expense.category=updated_expense.category
    db_expense.description=updated_expense.description
    db_expense.date=updated_expense.date
    db.commit()
    db.refresh(db_expense)
    return db_expense



# Testing Git modification tracking

# Change made inside feature-test branch