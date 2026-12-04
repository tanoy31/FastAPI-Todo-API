from fastapi import FastAPI,Depends,HTTPException,APIRouter,Query
from pydantic import BaseModel
from models import User
from fastapi.responses import JSONResponse
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from database import SessionLocal,engine
from typing import Annotated,Optional
from fastapi.security import OAuth2PasswordRequestForm,OAuth2PasswordBearer
from jose import jwt,JWTError
from datetime import timedelta,datetime,timezone
import models
from router.auth import get_current_user
from models import Todos

router=APIRouter()

def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency=Annotated[Session,Depends(get_db)]
user_dependency=Annotated[dict,Depends(get_current_user)]

@router.get("/admin/view")
def read_all(user:user_dependency,db:db_dependency):
    if user is None or user.get('role') !='admin':
        raise HTTPException(status_code=401,detail="Failed Authentication")
    return db.query(Todos).all()

@router.delete('/admin/delete/{todo_id}')
def delete(user:user_dependency,db:db_dependency, todo_id:int):
    if user is None or user.get('role')!='admin':
        raise HTTPException(status_code=401,detail="Failed Authentication")
    
    todo= db.query(Todos).filter(Todos.id==todo_id).first()
    if todo is None:
        raise HTTPException(status_code=404,detail="Id not found in database")

    db.query(Todos).filter(Todos.id==todo_id).delete()
    db.commit()
    return JSONResponse(status_code=201,content="todo deleted successfully")   
