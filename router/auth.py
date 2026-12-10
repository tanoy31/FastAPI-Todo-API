from fastapi import FastAPI,Depends,HTTPException,APIRouter,Query
from pydantic import BaseModel,Field
from models import User
from fastapi.responses import JSONResponse
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from database import SessionLocal
from typing import Annotated,Optional
from fastapi.security import OAuth2PasswordRequestForm,OAuth2PasswordBearer
from jose import jwt,JWTError
from datetime import timedelta,datetime,timezone

router=APIRouter()

bcrypt_context=CryptContext(schemes=['bcrypt'],deprecated='auto')
OAuth2_brarer=OAuth2PasswordBearer(tokenUrl='login')
SECRET_KEY='0b47b96f8d66d61ac42c7d57388dc6f68e6be37444fdfc8f3688e1df17327dbb'
ALGORITHM='HS256'
class CreateUser(BaseModel):
    email:str
    username:str
    firstname:str
    lastname:str
    password:str
    role:str
    phoneNumber:str

class Update_User(BaseModel):
    email:Optional[str]=Field(default=None)
    username:Optional[str]=Field(default=None)
    firstname:Optional[str]=Field(default=None)
    lastname:Optional[int]=Field(default=None)
    phoneNumber:Optional[str]=Field(default=None)
class Update_Password(BaseModel):
    current_password:str
    new_password:str

class Token(BaseModel):
    access_token:str
    token_type:str
    user_role:str

def authenticate_user(username,password,db):
    user=db.query(User).filter(User.username==username).first()
    if user is None:
        return False
    if bcrypt_context.verify(password,user.hash_password):
        return user
    return False

def create_access_token(username:str,user_id:int,user_role:str,expires_delta:timedelta):
    encode={'sub':username,'id':user_id,'role':user_role}
    expires=datetime.now(timezone.utc)+expires_delta
    encode.update({'exp':expires})
    return jwt.encode(encode,SECRET_KEY,algorithm=ALGORITHM)

def get_current_user(token:Annotated[str,Depends(OAuth2_brarer)]):
    try:
        payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        username:str=payload.get('sub')
        user_id:int=payload.get('id')
        user_role:str=payload.get('role')

        if username is None or user_id is None:
            raise HTTPException(status_code=404,detail="user not found")
        return {'username':username,'id':user_id,'role':user_role}
    
    except JWTError:
        raise HTTPException(status_code=404,detail="user not found")
    
def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency=Annotated[Session,Depends(get_db)]
user_dependency=Annotated[dict,Depends(get_current_user)]

@router.post("/createuser")
def create_user(db:db_dependency,new_user:CreateUser):
    user_model=User(
        email=new_user.email,
        username=new_user.username,
        firstname=new_user.firstname,
        lastname=new_user.lastname,
        hash_password=bcrypt_context.hash(new_user.password),
        is_active=True,
        role=new_user.role,
        phoneNumber=new_user.phoneNumber
    )
    db.add(user_model)
    db.commit()
    return JSONResponse(status_code=201,content="User created successfully")

@router.post('/login',response_model=Token)
def login(db:db_dependency,form_data:Annotated[OAuth2PasswordRequestForm,Depends()]):
    user=authenticate_user(form_data.username,form_data.password,db)
    if not user:
        return "Login failed"
    token=create_access_token(user.username,user.id,user.role,timedelta(minutes=60))
    return {"access_token": token, "token_type": "bearer","user_role": user.role}

@router.put("/edituser")
def update_user(user:user_dependency,db:db_dependency,update_user:Update_User):
    if user is None:
        raise HTTPException(status_code=401,detail="Failed Authentication")
    
    user= db.query(User).filter(User.id==user.get('id')).first()
    
    update_data=update_user.model_dump(exclude_unset=True)

    for key,value in update_data.items():
        setattr(user,key,value)
    db.commit()
    return JSONResponse(status_code=201,content="User updated successfully")

@router.put("/updatepassword")
def update_password(user:user_dependency,db:db_dependency,update_password:Update_Password):
    if user is None:
        raise HTTPException(status_code=401,detail="Failed Authentication")
    
    user= db.query(User).filter(User.id==user.get('id')).first()
    
    if not bcrypt_context.verify(update_password.current_password,user.hash_password):
        raise HTTPException(status_code=404,detail="Wrong password")

    user.hash_password=bcrypt_context.hash(update_password.new_password)
    db.add(user)
    db.commit()
    return JSONResponse(status_code=201,content="Password updated successfully")